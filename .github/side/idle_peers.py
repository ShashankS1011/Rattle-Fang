"""Measure a server that holds idle persistent connections, alone and next to active clients."""

import json
import os
import selectors
import socket
import statistics
import subprocess
import sys
import tempfile
import time

REQUEST = b"GET /plaintext HTTP/1.1\r\nHost: x\r\n\r\n"
BODY = b"Hello, World!"
IDLE_SECONDS = 5


def cpu_ns(pid):
    total = 0
    for task in os.listdir(f"/proc/{pid}/task"):
        with open(f"/proc/{pid}/task/{task}/schedstat") as stats:
            total += int(stats.read().split()[0])
    return total


def cpu_percent(pid, seconds):
    before, start = cpu_ns(pid), time.monotonic_ns()
    time.sleep(seconds)
    return round(100 * (cpu_ns(pid) - before) / (time.monotonic_ns() - start), 3)


def open_idle(port, count, limit):
    """Get one response on each connection and keep it open. Return the sockets with their answer times."""
    selector = selectors.DefaultSelector()
    for _ in range(count):
        peer = socket.create_connection(("127.0.0.1", port), timeout=5)
        peer.sendall(REQUEST)
        selector.register(peer, selectors.EVENT_READ, bytearray())
    answered, start = {}, time.monotonic()
    while len(answered) < count and time.monotonic() - start < limit:
        for key, _ in selector.select(0.05):
            key.data.extend(key.fileobj.recv(4096))
            if key.data.endswith(BODY):
                answered[key.fileobj] = time.monotonic()
                selector.unregister(key.fileobj)
    return answered, [key.fileobj for key in selector.get_map().values()]


def closings(answered, limit):
    """How long after its idle deadline the server closed each connection, in milliseconds."""
    selector = selectors.DefaultSelector()
    for peer in answered:
        selector.register(peer, selectors.EVENT_READ)
    late, start = [], time.monotonic()
    while len(late) < len(answered) and time.monotonic() - start < limit:
        for key, _ in selector.select(0.05):
            now = time.monotonic()
            try:
                assert key.fileobj.recv(16) == b""
            except ConnectionResetError:
                pass
            selector.unregister(key.fileobj)
            late.append(1e3 * (now - answered[key.fileobj] - IDLE_SECONDS))
    return late


def load(client, port, clients, total):
    return subprocess.Popen(
        [client, "-port", str(port), "-clients", str(clients), "-requests", str(total // clients), "-batch", "16"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)


def result(process):
    raw = json.loads(process.communicate(timeout=60)[0])
    times = sorted(raw["latency_ns"])
    at = lambda q: round(times[max(0, -(-len(times) * q // 100) - 1)] / 1e6, 3) if times else None
    return dict(requests=len(times), errors=len(raw["errors"]), first_error=raw["errors"][:1],
                requests_per_second=round(1e9 * len(times) / raw["elapsed_ns"]),
                p50_ms=at(50), p99_ms=at(99), max_ms=round(times[-1] / 1e6, 3) if times else None)


def run(server_path, client, idle):
    with tempfile.TemporaryFile("w+") as out:
        server = subprocess.Popen([server_path], stdin=subprocess.PIPE, stdout=out)
        try:
            while True:
                out.seek(0)
                line = out.read()
                if line.endswith("\n"):
                    break
                time.sleep(0.02)
            port = int(line.split()[1])
            report = dict(idle=idle, cpu_percent_without_connections=cpu_percent(server.pid, 1))
            answered, unanswered = open_idle(port, idle, 1)
            report.update(answered=len(answered), unanswered=len(unanswered),
                          cpu_percent_with_idle_connections=cpu_percent(server.pid, 1))
            report["active"] = result(load(client, port, 16, 32768))
            if answered:
                # Cover the moment when all of them expire together.
                time.sleep(max(0, min(answered.values()) + IDLE_SECONDS - 0.3 - time.monotonic()))
                active = load(client, port, 16, 65536)
                late = closings(answered, 10)
                report["active_during_expiry"] = result(active)
                report["closed"] = len(late)
                if late:
                    report["close_after_deadline_ms"] = dict(
                        minimum=round(min(late), 1), median=round(statistics.median(late), 1), maximum=round(max(late), 1))
            for peer in [*answered, *unanswered]:
                peer.close()
            return report
        finally:
            server.stdin.close()
            server.wait(timeout=30)


if __name__ == "__main__":
    client = sys.argv[1]
    for repetition in range(1, 4):
        for path in sys.argv[2:]:
            for idle in (0, 64, 1000):
                print(json.dumps(dict(server=os.path.basename(path)[:9], repetition=repetition, **run(path, client, idle))),
                      flush=True)

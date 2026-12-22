"""Side checks for the scheduler: handlers that compute, and the tail of new connections.

Arguments: the request generator, then one server executable per revision. Every
server accepts `--work=N`, which makes the plaintext handler compute N rounds.
"""

import json
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from idle_peers import cpu_ns, result  # noqa: E402


def switches(pid):
    total = 0
    for task in os.listdir(f"/proc/{pid}/task"):
        with open(f"/proc/{pid}/task/{task}/status") as status:
            total += sum(int(line.split()[1]) for line in status if "ctxt_switches" in line)
    return total


def measure(server_path, client, rounds, clients, total, batch, pinned, gogc):
    environment = dict(os.environ, GOGC=gogc)
    prefix = ["taskset", "-c", "0-2"] if pinned else []
    client_prefix = ["taskset", "-c", "3"] if pinned else []

    def load(count):
        return result(subprocess.Popen(
            [*client_prefix, client, "-port", str(port), "-clients", str(clients), "-requests", str(count // clients),
             "-batch", str(batch)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=environment))

    with tempfile.TemporaryFile("w+") as out:
        server = subprocess.Popen([*prefix, server_path, f"--work={rounds}"], stdin=subprocess.PIPE, stdout=out)
        try:
            while True:
                out.seek(0)
                line = out.read()
                if line.endswith("\n"):
                    break
                if server.poll() is not None:
                    raise RuntimeError(f"server ended with {server.returncode}")
                time.sleep(0.02)
            port = int(line.split()[1])
            load(clients * 4)
            changed, used = switches(server.pid), cpu_ns(server.pid)
            report = load(total)
            count = max(1, report["requests"])
            report["switches_per_request"] = round((switches(server.pid) - changed) / count, 2)
            report["cpu_us_per_request"] = round((cpu_ns(server.pid) - used) / count / 1e3, 1)
            return report
        finally:
            server.stdin.close()
            server.wait(timeout=30)


if __name__ == "__main__":
    client, servers = sys.argv[1], sys.argv[2:]
    cases = [("computing", rounds, clients, 32768, 16, pinned, "100")
             for pinned in (True, False) for rounds in (10000, 30000) for clients in (16, 64, 256)]
    cases += [("new-tcp", 0, clients, 65536, 1, False, gogc) for clients in (256, 1024) for gogc in ("100", "off")]
    for repetition in range(5):
        order = servers[repetition % len(servers):] + servers[:repetition % len(servers)]
        for check, rounds, clients, total, batch, pinned, gogc in cases:
            for path in order:
                print(json.dumps(dict(check=check, server=os.path.basename(path)[:12], repetition=repetition, rounds=rounds,
                                      clients=clients, pinned=pinned, gogc=gogc,
                                      **measure(path, client, rounds, clients, total, batch, pinned, gogc))), flush=True)

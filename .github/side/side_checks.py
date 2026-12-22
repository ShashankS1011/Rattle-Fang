"""Side checks for the scheduling prototypes: idle peers, and handlers that block.

Arguments: the request generator, then one server executable per revision. Every
server accepts `--sleep-us=N`, which makes the plaintext handler sleep that long.
"""

import json
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from idle_peers import load, result, run  # noqa: E402


def switches(pid):
    total = 0
    for task in os.listdir(f"/proc/{pid}/task"):
        with open(f"/proc/{pid}/task/{task}/status") as status:
            total += sum(int(line.split()[1]) for line in status if "ctxt_switches" in line)
    return total


def blocking(server_path, client, sleep_us, clients, total):
    with tempfile.TemporaryFile("w+") as out:
        server = subprocess.Popen([server_path, f"--sleep-us={sleep_us}"], stdin=subprocess.PIPE, stdout=out)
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
            result(load(client, port, clients, clients * 4))
            before = switches(server.pid)
            report = result(load(client, port, clients, total))
            report["switches_per_request"] = round((switches(server.pid) - before) / max(1, report["requests"]), 2)
            return report
        finally:
            server.stdin.close()
            server.wait(timeout=30)


if __name__ == "__main__":
    client, servers = sys.argv[1], sys.argv[2:]
    for repetition in range(1, 4):
        order = servers if repetition % 2 else servers[::-1]
        for path in order:
            name = os.path.basename(path)[:12]
            for sleep_us, clients, total in ((200, 64, 32768), (1000, 64, 32768), (1000, 256, 32768), (10000, 256, 8192)):
                print(json.dumps(dict(check="blocking", server=name, repetition=repetition, sleep_us=sleep_us, clients=clients,
                                      **blocking(path, client, sleep_us, clients, total))), flush=True)
            for idle in (0, 64, 1000):
                print(json.dumps(dict(check="idle", server=name, repetition=repetition, **run(path, client, idle))), flush=True)

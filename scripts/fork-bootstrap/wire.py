"""Observe the fork listener before connecting; require Fang's complete fixed response."""

import socket
import subprocess
import sys
from pathlib import Path


def main(binary):
    with subprocess.Popen([binary], stdout=subprocess.PIPE, text=True) as server:
        try:
            port = int(server.stdout.readline())
            rows = subprocess.check_output(
                ["ss", "-Hlnpt4", f"sport = :{port}"], text=True
            ).splitlines()
            print(*rows, sep="\n", flush=True)
            cap = int(Path("/proc/sys/net/core/somaxconn").read_text())
            print(f"requested=4096 somaxconn={cap}", flush=True)
            if cap <= 128:
                raise ValueError("somaxconn cannot distinguish this case from the stock backlog")
            if len(rows) != 1 or f"pid={server.pid}," not in rows[0]:
                raise ValueError("cannot identify the probe's listening socket")
            state, _, send_q, address, *_ = rows[0].split()
            if (state, int(send_q), address) != ("LISTEN", min(4096, cap), f"127.0.0.1:{port}"):
                raise ValueError("listener address or effective backlog differs")
            with socket.create_connection(("127.0.0.1", port), timeout=5) as client:
                client.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n")
                with client.makefile("rb") as wire:
                    response = wire.read()
            print(repr(response))
            if response != b"HTTP/1.1 200 OK\r\nConnection: close\r\nContent-Length: 3\r\n\r\nOK\n":
                raise ValueError("unexpected wire response")
            if server.wait(timeout=5) != 0:
                raise RuntimeError("consumer failed")
        finally:
            if server.poll() is None:
                server.kill()


if __name__ == "__main__":
    main(sys.argv[1])

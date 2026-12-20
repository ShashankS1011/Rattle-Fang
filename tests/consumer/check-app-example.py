"""Run the serial and concurrent App examples and check their HTTP/1.1 behavior."""

import socket
import subprocess
import time
from pathlib import Path


def check_app(binary, port):
    with subprocess.Popen([binary]) as app:
        try:
            deadline = time.monotonic() + 5
            while True:
                if app.poll() is not None:
                    raise RuntimeError(f"{binary} exited during startup: {app.returncode}")
                try:
                    client = socket.create_connection(("127.0.0.1", port), timeout=1)
                    break
                except ConnectionRefusedError:
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.02)
            with client:
                client.settimeout(5)
                client.sendall(b"GET /healthz HTTP/1.1\r\nHost: localhost\r\n\r\n" * 100)
                head = b"HTTP/1.1 200 OK\r\n"
                payload = b"Content-Type: text/plain; charset=utf-8\r\nContent-Length: 6\r\n\r\nready\n"
                expected = (head + payload) * 99 + head + b"Connection: close\r\n" + payload
                with client.makefile("rb") as wire:
                    if wire.read(len(expected)) != expected or wire.read(1) != b"":
                        raise ValueError(f"{binary} returned unexpected responses or missed its connection cap")
            if app.poll() is not None:
                raise RuntimeError(f"{binary} stopped after serving a connection")
        finally:
            if app.poll() is None:
                try:
                    app.kill()
                except ProcessLookupError:
                    pass


def main():
    snippet = Path("../../README.md").read_text().split("```rattle\n", 1)[1].split("```", 1)[0]
    if snippet != Path("app_example.rt").read_text():
        raise ValueError("the README example differs from the built source")
    check_app("bazel-bin/app_example", 8080)
    check_app("bazel-bin/app_concurrent_example", 8081)


if __name__ == "__main__":
    main()

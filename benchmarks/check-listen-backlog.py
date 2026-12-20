#!/usr/bin/env python3
"""Verify effective Send-Q for the proof-enabled Fang benchmark listener."""

from pathlib import Path
import subprocess
import sys
import tempfile

from run import SERVER_TIMEOUT, await_port, calibrate_send_q, listener_context


def main(binary):
    calibration = calibrate_send_q()
    if calibration["status"] != "passed":
        raise RuntimeError(f"Send-Q calibration failed: {calibration}")
    limit = calibration["somaxconn"]
    if limit <= 128:
        raise RuntimeError(f"somaxconn={limit} makes the two expected Send-Q values indistinguishable")
    with tempfile.TemporaryDirectory() as directory:
        stdout = Path(directory) / "server.stdout"
        for requested, args in ((128, []), (4096, ["4096"])):
            with stdout.open("w") as out:
                server = subprocess.Popen([binary, *args], stdin=subprocess.PIPE, stdout=out)
            try:
                port = await_port(server, stdout)
                identity = listener_context(server.pid, port, calibration)["identity"]
                expected = min(requested, limit)
                if identity["status"] != "measured" or identity["value"]["send_q"] != expected:
                    raise RuntimeError(f"requested {requested}, expected Send-Q {expected}: {identity}")
                print(f"requested {requested}: Send-Q {expected}, somaxconn {limit}")
            finally:
                server.stdin.close()
                try:
                    server.wait(timeout=SERVER_TIMEOUT)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
                    raise
            if server.returncode:
                raise RuntimeError(f"Fang server exited with {server.returncode}")


if __name__ == "__main__":
    main(sys.argv[1])

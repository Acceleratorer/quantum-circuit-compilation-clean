"""Stream a Kickmix text export, retaining only adjacent CCX/CSWAP runs."""
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

from compact import km, OUT
from linear_runs import optimize


def main(path):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != "85ce563cc62f6f1e8bbd4c7ba00cc20e3db6c24d9e01ea10603e8f04ffd54bf0":
        raise ValueError("V7 DQI hash mismatch")
    with tempfile.TemporaryDirectory(dir=path.parent) as scratch:
        kmx = Path(scratch) / "dqi.kmx"
        c = km.Circuit.from_file(path, format="kmb")
        static = int(c.operation_statistics().num_toffoli_like)
        c.to_file(kmx, format="kmx")
        del c
        print("KMX bytes", kmx.stat().st_size, flush=True)
        # A gap in byte offsets ends the current run, including metadata,
        # classical conditions and every nonmatching operation.
        gate = re.compile(rb"(?m)^(?:CCX|CSWAP) q[0-9]+ q[0-9]+ q[0-9]+\r?\n")
        count = blocks = saved = offset = 0
        end = -1
        run = []

        def flush():
            nonlocal blocks, saved
            if len(run) > 1:
                _, n, gain = optimize(b"".join(run).decode("ascii"))
                blocks += n
                saved += gain
            run.clear()

        with kmx.open("rb") as stream:
            while chunk := stream.read(8 << 20):
                chunk += stream.readline()
                if not chunk.endswith(b"\n"):
                    chunk += b"\n"
                for match in gate.finditer(chunk):
                    if offset + match.start() != end:
                        flush()
                    run.append(match.group())
                    count += 1
                    end = offset + match.end()
                offset += len(chunk)
        flush()
    if not count:
        raise ValueError("No quantum CCX/CSWAP gates parsed")
    report = dict(sha256=digest, static=static, eligible_gates=count, blocks=blocks, saved=saved)
    print(report)
    (OUT / "v7-dqi.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

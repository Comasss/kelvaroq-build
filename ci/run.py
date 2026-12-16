"""Run a command, stream its output, and on failure report the tail of the output as
GitHub Actions error annotations (visible without signing in, unlike the raw log).

    python ci/run.py TITLE -- COMMAND [ARGS...]
"""

import subprocess
import sys


def escape(text):
    return text.replace("%", "%25").replace("\r", "").replace("\n", "%0A")


def main():
    if "--" not in sys.argv:
        sys.exit(__doc__)
    split = sys.argv.index("--")
    title = " ".join(sys.argv[1:split]) or "command"
    command = sys.argv[split + 1:]
    lines = []
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    for raw in proc.stdout:
        line = raw.decode("utf-8", "replace")
        sys.stdout.write(line)
        sys.stdout.flush()
        lines.append(line.rstrip("\r\n"))
        if len(lines) > 400:
            del lines[:100]
    code = proc.wait()
    if code != 0:
        tail = lines[-160:]
        chunks = [tail[i:i + 40] for i in range(0, len(tail), 40)]
        for n, chunk in enumerate(chunks, 1):
            print(f"::error title={title} ({n}/{len(chunks)})::" + escape("\n".join(chunk)), flush=True)
    sys.exit(code)


if __name__ == "__main__":
    main()

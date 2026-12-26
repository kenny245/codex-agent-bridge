"""Send one UTF-8 text request to the installed DeepSeek Harness CLI."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PATCH = Path(__file__).with_name("headless.yml").resolve()
PREFIX = ("Use only the text below. Do not use tools, access files or delegate. "
          "Follow the requested language and format. Otherwise use the task's language.\n\n")


def find_cli():
    override = os.environ.get("CODEX_DSH_CLI")
    if override:
        path = Path(override)
        if not path.is_absolute() or not path.is_file():
            raise RuntimeError("Set CODEX_DSH_CLI to the absolute path of dsh.cmd.")
        return path
    candidates = []
    for key, folder in (("LOCALAPPDATA", "Programs/DeepSeek Harness"),
                        ("ProgramFiles", "DeepSeek Harness")):
        if os.environ.get(key):
            candidates.append(Path(os.environ[key]) / folder / "resources/runtime/cli/bin/dsh.cmd")
    candidates.extend(Path(folder) / name for folder in os.get_exec_path()
                      if Path(folder).is_absolute() for name in ("dsh.cmd", "dsh.exe"))
    for path in candidates:
        if path.is_file():
            return path
    raise RuntimeError("DeepSeek Harness not found. Set CODEX_DSH_CLI to the full path of dsh.cmd.")


def stop_tree(proc):
    # dsh.cmd starts Electron as a child. Terminating cmd.exe alone leaves it running.
    if proc.poll() is None:
        try:
            subprocess.run(
                [str(Path(os.environ["SystemRoot"]) / "System32/taskkill.exe"),
                 "/PID", str(proc.pid), "/T", "/F"],
                capture_output=True, timeout=5, creationflags=subprocess.CREATE_NO_WINDOW,
            )
        except (OSError, subprocess.TimeoutExpired):
            pass
        if proc.poll() is None:
            proc.kill()


def ask(task, timeout):
    cli = find_cli()
    if not PATCH.is_file():
        raise RuntimeError("Missing headless.yml next to ask.py.")
    command = [str(cli), "headless", "--patch", str(PATCH),
               "--permission-mode", "read-only", "--approval-policy", "never", "-"]
    # Do not pass user text through cmd.exe or run in the caller's repository.
    with tempfile.TemporaryDirectory(prefix="dsh-text-") as cwd:
        with subprocess.Popen(
            command, cwd=cwd, env=dict(os.environ, TEMP=cwd, TMP=cwd),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW,
        ) as proc:
            try:
                out, err = proc.communicate((PREFIX + task).encode("utf-8"), timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                stop_tree(proc)
                raise

    # Harness may include reasoning or session details on stderr. Never echo it.
    if proc.returncode:
        for code in (b"ACCOUNT_SIGN_IN_REQUIRED", b"MISSING_CREDENTIAL", b"UNAUTHORIZED"):
            if code in err:
                raise RuntimeError(f"{code.decode()} — check your DeepSeek Harness desktop sign-in.")
        raise RuntimeError(f"DeepSeek Harness exited with code {proc.returncode}.")
    answer = out.decode("utf-8-sig").strip()
    if not answer:
        raise RuntimeError("DeepSeek Harness returned no answer.")
    return answer


def main():
    parser = argparse.ArgumentParser(description="Send one UTF-8 text task through stdin.")
    parser.add_argument("--timeout", type=int, default=90, help="Timeout in seconds (default 90)")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if sys.stdin.isatty():
        parser.error("Pipe a UTF-8 task to stdin.")
    try:
        text = sys.stdin.buffer.read().decode("utf-8-sig").strip()
    except UnicodeDecodeError:
        parser.error("Expected a UTF-8 prompt.")
    if not text:
        parser.error("Empty prompt.")
    try:
        answer = ask(text, args.timeout)
    except subprocess.TimeoutExpired:
        print(f"DeepSeek Harness timed out after {args.timeout} seconds.", file=sys.stderr)
        return 124
    except (OSError, RuntimeError, UnicodeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    sys.stdout.buffer.write((answer + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

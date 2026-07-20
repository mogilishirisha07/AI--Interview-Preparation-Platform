"""
utils/code_runner.py
---------------------
Executes student-submitted Python code for the Coding Interview Module.

Safety approach (appropriate for a local student learning tool, not a
public-facing production judge):
  - Runs in a separate subprocess (not in-process exec) so a crash or
    infinite loop cannot take down the Flask server.
  - Hard timeout via subprocess.run(timeout=...).
  - Executed with the given stdin, output captured and compared to the
    expected output.
  - Restricted to python3 interpreter only, no shell=True, no network
    access assumptions.

For a production/public deployment you would additionally sandbox this
in a container (e.g. Docker with no network + read-only FS + resource
limits) — noted in README.md.
"""

import subprocess
import sys
import tempfile
import os


def run_python_code(code: str, stdin_data: str = "", timeout: int = 5):
    """
    Runs `code` as a standalone Python script, feeding `stdin_data` on stdin.
    Returns dict: {stdout, stderr, timed_out, error}
    """
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        proc = subprocess.run(
            [sys.executable, tmp_path],
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "timed_out": False,
            "error": None,
        }
    except subprocess.TimeoutExpired:
        return {"stdout": "", "stderr": "", "timed_out": True, "error": "Execution timed out."}
    except Exception as e:
        return {"stdout": "", "stderr": str(e), "timed_out": False, "error": str(e)}
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass


def compare_output(actual: str, expected: str):
    """Whitespace-tolerant comparison of program output vs expected output."""
    return (actual or "").strip() == (expected or "").strip()

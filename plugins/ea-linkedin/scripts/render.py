#!/usr/bin/env python3
"""
Self-healing entrypoint for EA image generation.

Problem this solves: generate_image.py needs Pillow, and a user's default
Python may not have it (or may be a broken install). Rather than failing, this
wrapper guarantees a Python-with-Pillow exists, then forwards ALL arguments to
generate_image.py unchanged.

Order of resolution:
  1. If the current interpreter already imports PIL, use it.
  2. Else reuse a plugin-managed venv at ~/.ea-linkedin-plugin/venv if it has PIL.
  3. Else build that venv from the first base Python that can create a venv with
     a working pip and install Pillow. Tries several candidates so one broken
     Python (e.g. a Homebrew build with a bad ensurepip) does not block us.
  4. If nothing works, print clear manual instructions and exit 1.

Stdlib only (this wrapper must run BEFORE Pillow is guaranteed).

Usage (identical to generate_image.py):
    python render.py <config.json> [--source PHOTO] [--logo EA_LOGO] [--out OUT.png]
"""

import os
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
GENERATOR = SCRIPT_DIR / "generate_image.py"
VENV_DIR = Path.home() / ".ea-linkedin-plugin" / "venv"


def venv_python(venv_dir):
    """Return the python executable path inside a venv for this OS."""
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def has_pillow(python_exe):
    try:
        r = subprocess.run(
            [str(python_exe), "-c", "import PIL"],
            capture_output=True, timeout=60,
        )
        return r.returncode == 0
    except Exception:
        return False


def candidate_base_pythons():
    """Ordered, de-duplicated list of Pythons that might be able to build a venv."""
    cands = [
        sys.executable,
        "/usr/bin/python3",          # Apple system python on macOS (reliable venv)
        "/opt/homebrew/bin/python3",
        "/usr/local/bin/python3",
        "python3.12", "python3.11", "python3.10", "python3",
    ]
    seen, out = set(), []
    for c in cands:
        if not c:
            continue
        # Resolve bare names to a real path when possible; keep as-is otherwise.
        key = c
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out


def build_venv():
    """Try to build VENV_DIR with Pillow. Returns the venv python path or None."""
    VENV_DIR.parent.mkdir(parents=True, exist_ok=True)
    for base in candidate_base_pythons():
        try:
            # Fresh attempt: remove any half-built venv from a prior failed base.
            if VENV_DIR.exists():
                import shutil
                shutil.rmtree(VENV_DIR, ignore_errors=True)
            create = subprocess.run(
                [base, "-m", "venv", str(VENV_DIR)],
                capture_output=True, text=True, timeout=180,
            )
            if create.returncode != 0:
                continue
            vpy = venv_python(VENV_DIR)
            if not Path(vpy).exists():
                continue
            print(f"[render] provisioning Pillow via {base} (first run only, may take a minute)...",
                  file=sys.stderr)
            subprocess.run([str(vpy), "-m", "pip", "install", "--quiet", "--upgrade", "pip"],
                           capture_output=True, text=True, timeout=300)
            inst = subprocess.run([str(vpy), "-m", "pip", "install", "--quiet", "pillow"],
                                  capture_output=True, text=True, timeout=600)
            if inst.returncode == 0 and has_pillow(vpy):
                return vpy
        except Exception:
            continue
    return None


def resolve_interpreter():
    # 1. current interpreter already has Pillow
    if has_pillow(sys.executable):
        return sys.executable
    # 2. existing managed venv
    vpy = venv_python(VENV_DIR)
    if Path(vpy).exists() and has_pillow(vpy):
        return str(vpy)
    # 3. build it
    built = build_venv()
    if built:
        return str(built)
    return None


def main():
    if not GENERATOR.exists():
        sys.exit(f"[render] cannot find generator at {GENERATOR}")
    interp = resolve_interpreter()
    if interp is None:
        sys.exit(
            "[render] could not find or provision a Python with Pillow.\n"
            "Fix manually, then retry:\n"
            "    python3 -m venv ~/.ea-linkedin-plugin/venv\n"
            "    ~/.ea-linkedin-plugin/venv/bin/pip install pillow\n"
            "If `python3 -m venv` fails, install a working Python 3 (e.g. from python.org) and retry."
        )
    # Forward every argument unchanged to the real generator.
    cmd = [interp, str(GENERATOR)] + sys.argv[1:]
    sys.exit(subprocess.call(cmd))


if __name__ == "__main__":
    main()

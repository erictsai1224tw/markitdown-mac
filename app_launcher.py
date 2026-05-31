"""PyInstaller entry point.

Runs the desktop app as a proper package import so that relative imports
inside ``markitdown_web`` resolve. Pointing PyInstaller directly at
``desktop.py`` would execute it as ``__main__`` with no parent package,
which breaks ``from .converter import ...``.

Supports ``--selftest``: convert a tiny in-memory document and exit, so a
packaged build can be verified end-to-end (including magika model loading)
without opening the GUI.
"""

import sys


def _selftest() -> int:
    from markitdown_web.converter import convert_bytes

    result = convert_bytes("selftest.csv", b"name,age\nAlice,30\n")
    if result["error"] is None and "| name | age |" in (result["markdown"] or ""):
        print("SELFTEST OK")
        return 0
    print("SELFTEST FAILED:", result["error"], repr(result["markdown"])[:80])
    return 1


def main() -> None:
    if "--selftest" in sys.argv:
        sys.exit(_selftest())
    from markitdown_web.desktop import main as run_app

    run_app()


if __name__ == "__main__":
    main()

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BE_DIR = Path(__file__).resolve().parents[1]
from docker_test_support import ensure_backend_is_ready

TESTS = (
    ("M1 (Auth, Refresh Rotation, Logout, RBAC)", "test_auth_flow.py"),
    ("M3 (Tieu luan)", "test_essay_flow.py"),
    ("M4 (Dang ky Do an)", "test_project_flow.py"),
    ("M5 (Moc nop Do an)", "test_milestone_flow.py"),
    ("M6 (Nhan xet, diem, cong bo, thong ke)", "test_result_flow.py"),
    ("Full E2E (Auth + M4 -> M5 -> M6)", "test_submission_e2e_flow.py"),
)


def main() -> int:
    try:
        ensure_backend_is_ready()
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    for index, (name, script) in enumerate(TESTS, start=1):
        print(f"[{index}/6] Chay test {name}...", flush=True)
        result = subprocess.run(
            [sys.executable, str(BE_DIR / "tests" / script)],
            cwd=BE_DIR,
            check=False,
        )
        if result.returncode:
            return result.returncode

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

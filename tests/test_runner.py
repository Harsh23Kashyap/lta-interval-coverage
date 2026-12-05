import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(PKG, "scripts", "run_slice.py")


def test_runner_refuses_existing_output(tmp_path):
    out = tmp_path / "run"
    out.mkdir()
    proc = subprocess.run([sys.executable, RUNNER, str(out), "1", "1"], capture_output=True, text=True)
    assert proc.returncode != 0 and "FileExistsError" in proc.stderr


def test_runner_sealed_mode_checks_seal(tmp_path):
    proc = subprocess.run([sys.executable, RUNNER, str(tmp_path / "x"), "1", "1", "--sealed"], capture_output=True, text=True)
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        assert proc.returncode != 0
    assert not (tmp_path / "x").exists() or proc.returncode == 0

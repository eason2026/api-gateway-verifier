# -*- coding: utf-8 -*-
"""pytest 包装：直接复用 run.py 的离线自测。"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_selftest():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "run.py"),
                        "--selftest"],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "全部通过" in r.stdout

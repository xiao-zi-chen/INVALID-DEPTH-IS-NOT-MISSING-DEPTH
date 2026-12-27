"""Regenerate all static ProxFill project pages and the teaching demo."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py")], check=True, cwd=ROOT)
subprocess.run([sys.executable, str(ROOT / "scripts" / "build_learn_page.py")], check=True, cwd=ROOT)

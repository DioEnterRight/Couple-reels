"""Redraw both characters (every look) and every guest in the new look, then rebuild the rigs.

  python3 art/toon/build_all.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for script in ("vidhi.py", "abhishek.py", "crowd.py"):
    subprocess.run([sys.executable, os.path.join(HERE, script)], check=True)
subprocess.run([sys.executable, os.path.join(REPO, ".claude", "skills", "couple-reels", "tools", "prep_assets.py")], check=True)

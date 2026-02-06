
import os, sys
# Ensure project root on sys.path so 'uploader.*' is importable regardless of working dir
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from uploader.multisite_lab.gui import launch_gui

if __name__ == "__main__":
    launch_gui()

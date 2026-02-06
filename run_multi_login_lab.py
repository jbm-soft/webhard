#!/usr/bin/env python
import os, sys
# Ensure project root on path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from multisite.ui.login_lab import launch_gui

if __name__ == "__main__":
    launch_gui()

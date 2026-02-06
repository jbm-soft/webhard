try:
    from app.ui.login_tester import launch_gui
except ModuleNotFoundError:
    import sys, os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from app.ui.login_tester import launch_gui

if __name__ == "__main__":
    launch_gui()

from PyQt6.QtCore import pyqtSignal, QObject

class LogBus(QObject):
    sig = pyqtSignal(str)

logbus = LogBus()

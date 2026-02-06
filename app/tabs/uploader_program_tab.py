from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea
class UploaderProgramTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        area=QScrollArea(); area.setWidgetResizable(True)
        inner=QWidget(); area.setWidget(inner)
        v=QVBoxLayout(inner)
        v.addWidget(QLabel("전용 프로그램 업로드 자동화 (Windows UI 자동화 연동 지점)"))
        v.addWidget(QLabel("※ pywinauto/uiautomation 연동 및 요소 매핑 UI 추가 예정"))
        lay=QVBoxLayout(self); lay.addWidget(area)

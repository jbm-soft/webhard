def app_qss() -> str:
    return '''
    QWidget { font-size: 13px; }
    QLineEdit, QTextEdit, QListWidget, QComboBox, QSpinBox {
        border: 1px solid #d0d5dd; border-radius: 8px; padding: 6px;
        background: #ffffff;
    }
    QLabel.title {
        font-size: 18px; font-weight: 600; padding: 10px 12px;
        color: #222; background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 #f3f4f6, stop:1 #e5e7eb); border-radius: 10px;
        border: 1px solid #e5e7eb;
    }
    QPushButton { padding: 8px 12px; border-radius: 10px; border: 1px solid #d0d5dd; background: #f8fafc; }
    QPushButton:hover { background: #eef2ff; }
    QPushButton#primary { background: #6366f1; color: #fff; border: none; }
    QPushButton#primary:hover { background: #4f46e5; }
    QPushButton#add { background: #22c55e; color: #fff; border: none; }
    QPushButton#add:hover { background: #16a34a; }
    QPushButton#danger { background: #ef4444; color: #fff; border: none; }
    QPushButton#danger:hover { background: #dc2626; }
    QGroupBox { border: 1px solid #e5e7eb; border-radius: 10px; margin-top: 12px; }
    QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; }
    '''

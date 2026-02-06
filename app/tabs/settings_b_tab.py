from PySide6.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QGridLayout, QLabel, QSpinBox, QComboBox, QCheckBox, QScrollArea, QSizePolicy
from app.core.site_config import load_config, save_config

class SettingsBTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        
        content = QWidget()
        root=QVBoxLayout(content)
        root.setContentsMargins(15, 15, 15, 15)
        root.setSpacing(15)
        
        gb1=QGroupBox("간격/재시도 정책")
        gb1.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        g1=QGridLayout(gb1)
        g1.setContentsMargins(15, 15, 15, 15)
        g1.setSpacing(12)
        g1.setColumnStretch(0, 1)
        g1.setColumnStretch(1, 1)
        self.perFile=QSpinBox(); self.perFile.setRange(0,600); self.perFile.setValue(3)
        self.perFile.setMinimumHeight(28)
        self.perSite=QSpinBox(); self.perSite.setRange(0,3600); self.perSite.setValue(30)
        self.perSite.setMinimumHeight(28)
        self.retryMax=QSpinBox(); self.retryMax.setRange(0,10); self.retryMax.setValue(2)
        self.retryMax.setMinimumHeight(28)
        self.retryGap=QSpinBox(); self.retryGap.setRange(0,600); self.retryGap.setValue(15)
        self.retryGap.setMinimumHeight(28)
        g1.addWidget(QLabel("파일 간격(초):"),0,0); g1.addWidget(self.perFile,0,1)
        g1.addWidget(QLabel("사이트 간격(초):"),1,0); g1.addWidget(self.perSite,1,1)
        g1.addWidget(QLabel("재시도 최대:"),2,0); g1.addWidget(self.retryMax,2,1)
        g1.addWidget(QLabel("재시도 간격(초):"),3,0); g1.addWidget(self.retryGap,3,1)
        root.addWidget(gb1)
        
        gb2=QGroupBox("중복/구매 정책")
        gb2.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px; color: #888888;")
        g2=QGridLayout(gb2)
        g2.setContentsMargins(15, 15, 15, 15)
        g2.setSpacing(12)
        g2.setColumnStretch(0, 1)
        g2.setColumnStretch(1, 1)
        self.dup=QComboBox(); self.dup.addItems(["건너뛰기","덮어쓰기","새이름(접미사)"])
        self.dup.setMinimumHeight(28)
        self.dup.setEnabled(False)  # disable 처리
        self.dup.setStyleSheet("color: #888888; background-color: #f0f0f0;")
        self.autoFree=QCheckBox("무료 상단아이템 자동 사용"); self.autoFree.setChecked(True)
        self.autoFree.setEnabled(False)  # disable 처리
        self.autoFree.setStyleSheet("color: #888888;")
        self.autoPaid=QCheckBox("유료 자동구매(주의)"); self.autoPaid.setChecked(False)
        self.autoPaid.setEnabled(False)  # disable 처리
        self.autoPaid.setStyleSheet("color: #888888;")
        self.autoFree.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        self.autoPaid.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        g2.addWidget(QLabel("중복 파일 정책:"),0,0); g2.addWidget(self.dup,0,1)
        g2.addWidget(self.autoFree,1,0,1,2); g2.addWidget(self.autoPaid,2,0,1,2)
        root.addWidget(gb2)
        
        root.addStretch()
        scroll.setWidget(content)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        
        # 설정값 로드
        self._load_settings()
        
        # 설정값 변경 시 자동 저장
        self.perFile.valueChanged.connect(self._save_settings)
        self.perSite.valueChanged.connect(self._save_settings)
        self.retryMax.valueChanged.connect(self._save_settings)
        self.retryGap.valueChanged.connect(self._save_settings)
        self.dup.currentIndexChanged.connect(self._save_settings)
        self.autoFree.stateChanged.connect(self._save_settings)
        self.autoPaid.stateChanged.connect(self._save_settings)
    
    def _load_settings(self):
        """설정값 로드"""
        config = load_config()
        settings_b = config.get('settings_b', {})
        
        # 간격/재시도 정책 (나중에 사용)
        self.perFile.setValue(settings_b.get('gap_per_file', 3))
        self.perSite.setValue(settings_b.get('gap_per_site', 30))
        self.retryMax.setValue(settings_b.get('retry_max', 2))
        self.retryGap.setValue(settings_b.get('retry_gap', 15))
        
        # 중복/구매 정책 (나중에 사용)
        dup_policy = settings_b.get('dup_policy', '건너뛰기')
        index = self.dup.findText(dup_policy)
        if index >= 0:
            self.dup.setCurrentIndex(index)
        self.autoFree.setChecked(settings_b.get('auto_free_promo', True))
        self.autoPaid.setChecked(settings_b.get('auto_paid_promo', False))
    
    def _save_settings(self):
        """설정값 저장"""
        try:
            config = load_config()
            
            # settings_b가 없으면 생성
            if 'settings_b' not in config:
                config['settings_b'] = {}
            
            # 간격/재시도 정책
            config['settings_b']['gap_per_file'] = self.perFile.value()
            config['settings_b']['gap_per_site'] = self.perSite.value()
            config['settings_b']['retry_max'] = self.retryMax.value()
            config['settings_b']['retry_gap'] = self.retryGap.value()
            
            # 중복/구매 정책
            config['settings_b']['dup_policy'] = self.dup.currentText()
            config['settings_b']['auto_free_promo'] = self.autoFree.isChecked()
            config['settings_b']['auto_paid_promo'] = self.autoPaid.isChecked()
            
            save_config(config)
        except Exception as e:
            print(f"설정 저장 실패: {e}")

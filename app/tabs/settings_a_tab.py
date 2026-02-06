from PySide6.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QGridLayout, QLabel, QCheckBox, QSpinBox, QRadioButton, QScrollArea, QSizePolicy
from app.core.site_config import load_config, save_config

class SettingsATab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        # 전체 탭 disable 처리
        self.setEnabled(False)
        self.setStyleSheet("color: #888888; background-color: #f5f5f5;")
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setEnabled(False)  # 스크롤도 disable
        
        content = QWidget()
        root=QVBoxLayout(content)
        root.setContentsMargins(15, 15, 15, 15)
        root.setSpacing(15)
        
        gb1=QGroupBox("파일 등록 옵션")
        gb1.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        g1=QGridLayout(gb1)
        g1.setContentsMargins(15, 15, 15, 15)
        g1.setSpacing(12)
        g1.setColumnStretch(0, 1)  # 첫 번째 컬럼이 공간을 차지하도록
        g1.setColumnStretch(1, 1)  # 두 번째 컬럼도 공간을 차지하도록
        self.opt_move=QCheckBox("파일명으로 폴더 생성 후 이동")
        self.opt_split=QCheckBox("파일 분할 등록")
        self.opt_bundle=QCheckBox("파일 묶음 등록")
        # 텍스트가 잘리지 않도록 크기 정책 설정
        self.opt_move.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        self.opt_split.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        self.opt_bundle.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        g1.addWidget(self.opt_move,0,0,1,2); g1.addWidget(self.opt_split,1,0,1,1); g1.addWidget(self.opt_bundle,1,1,1,1)
        root.addWidget(gb1)
        
        gb2=QGroupBox("폴더 등록 옵션")
        gb2.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        g2=QGridLayout(gb2)
        g2.setContentsMargins(15, 15, 15, 15)
        g2.setSpacing(12)
        g2.setColumnStretch(0, 1)
        self.opt_img_all=QCheckBox("이미지 파일 모두 스냅샷으로 등록"); self.opt_img_all.setChecked(True)
        self.opt_img_sub=QCheckBox("images 폴더안의 이미지 내용에 등록"); self.opt_img_sub.setChecked(True)
        self.opt_img_all.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        self.opt_img_sub.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        g2.addWidget(self.opt_img_all,0,0,1,2); g2.addWidget(self.opt_img_sub,1,0,1,2)
        root.addWidget(gb2)
        
        gb3=QGroupBox("스냅샷 설정 (동영상 파일인 경우)")
        gb3.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        g3=QGridLayout(gb3)
        g3.setContentsMargins(15, 15, 15, 15)
        g3.setSpacing(12)
        g3.setColumnStretch(0, 1)
        g3.setColumnStretch(1, 1)
        g3.setColumnStretch(2, 1)
        self.viewSnap=QCheckBox("스냅샷 보기 설정"); self.viewSnap.setChecked(True)
        self.opt_disable_snapshot=QCheckBox("스냅샷 생성 금지"); self.opt_disable_snapshot.setChecked(False)
        self.viewSnap.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        self.opt_disable_snapshot.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        g3.addWidget(self.viewSnap,0,0,1,3); g3.addWidget(self.opt_disable_snapshot,1,0,1,3)
        self.cols=QSpinBox(); self.cols.setRange(1,10); self.cols.setValue(2)
        self.cols.setMinimumHeight(28)
        self.rows=QSpinBox(); self.rows.setRange(1,10); self.rows.setValue(3)
        self.rows.setMinimumHeight(28)
        self.count=QSpinBox(); self.count.setRange(1,20); self.count.setValue(6)
        self.count.setMinimumHeight(28)
        g3.addWidget(QLabel("가로:"),2,0); g3.addWidget(self.cols,2,1); g3.addWidget(QLabel("세로:"),2,2); g3.addWidget(self.rows,2,3); g3.addWidget(QLabel("스냅샷 수:"),2,4); g3.addWidget(self.count,2,5)
        self.rb_loc1=QRadioButton("폴더등록의 경우 그 폴더안에 생성"); self.rb_loc2=QRadioButton("파일 묶음 등록 시 SnapShot 폴더 생성")
        self.rb_loc1.setChecked(True)
        self.rb_loc1.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        self.rb_loc2.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        g3.addWidget(self.rb_loc1,3,0,1,3); g3.addWidget(self.rb_loc2,4,0,1,3)
        root.addWidget(gb3)
        
        root.addStretch()
        scroll.setWidget(content)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        
        # 설정값 로드
        self._load_settings()
        
        # 설정값 변경 시 자동 저장
        self.cols.valueChanged.connect(self._save_settings)
        self.rows.valueChanged.connect(self._save_settings)
        self.count.valueChanged.connect(self._save_settings)
        self.opt_disable_snapshot.stateChanged.connect(self._save_settings)
        self.viewSnap.stateChanged.connect(self._save_settings)
        self.rb_loc1.toggled.connect(self._save_settings)
        self.rb_loc2.toggled.connect(self._save_settings)
    
    def _load_settings(self):
        """설정값 로드"""
        from app.core.site_config import load_config
        config = load_config()
        settings_a = config.get('settings_a', {})
        
        # 스냅샷 설정
        self.cols.setValue(settings_a.get('snap_cols', 2))
        self.rows.setValue(settings_a.get('snap_rows', 3))
        self.count.setValue(settings_a.get('snap_count', 6))
        self.opt_disable_snapshot.setChecked(settings_a.get('snapshot_disabled', False))
        self.viewSnap.setChecked(settings_a.get('snapshot_view', True))
        
        # 스냅샷 저장 위치
        snap_location = settings_a.get('snap_location', 'in_folder')
        if snap_location == 'snapshot_folder':
            self.rb_loc2.setChecked(True)
        else:
            self.rb_loc1.setChecked(True)
    
    def _save_settings(self):
        """설정값 저장"""
        from app.core.site_config import load_config, save_config
        config = load_config()
        
        # 스냅샷 설정 저장
        config['settings_a']['snap_cols'] = self.cols.value()
        config['settings_a']['snap_rows'] = self.rows.value()
        config['settings_a']['snap_count'] = self.count.value()
        config['settings_a']['snapshot_disabled'] = self.opt_disable_snapshot.isChecked()
        config['settings_a']['snapshot_view'] = self.viewSnap.isChecked()
        
        # 스냅샷 저장 위치
        if self.rb_loc2.isChecked():
            config['settings_a']['snap_location'] = 'snapshot_folder'
        else:
            config['settings_a']['snap_location'] = 'in_folder'
        
        save_config(config)

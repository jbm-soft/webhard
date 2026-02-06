from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox, QGridLayout, QLabel, QComboBox, QPushButton, QListWidget, QListWidgetItem, QLineEdit, QScrollArea
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from core.site_config import load_accounts_yaml, load_favorites_yaml, save_favorites_yaml, load_site_categories_yaml, save_site_categories_yaml
from core.categories import CATEGORIES

class WebhardListTab(QWidget):
    def __init__(self, site_rows, parent=None):
        super().__init__(parent)
        self._current_site = ""
        self._favorites = load_favorites_yaml()
        self._site_categories = load_site_categories_yaml()  # 사이트별 선택된 카테고리

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        
        # 왼쪽 메인 영역 (테이블)
        left_widget = QWidget()
        left = QVBoxLayout(left_widget)
        left.setContentsMargins(10, 10, 10, 10)
        left.setSpacing(10)
        
        table = QTableWidget(0,4); self.table = table
        table.setHorizontalHeaderLabels(["선택","웹하드","아이디","카테고리"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        for key, uid in site_rows:
            r=table.rowCount(); table.insertRow(r)
            chk=QTableWidgetItem()
            # 파일스타는 쉐어박스와 통합이관으로 비활성화
            if key == "파일스타":
                chk.setCheckState(Qt.Unchecked)
                chk.setFlags(chk.flags() & ~Qt.ItemIsEnabled)  # 비활성화
                site_name_item = QTableWidgetItem(f"{key} (쉐어박스 통합)")
                site_name_item.setForeground(QColor(128, 128, 128))  # 회색
            else:
                chk.setCheckState(Qt.Checked)
                site_name_item = QTableWidgetItem(key)
            table.setItem(r,0,chk)
            table.setItem(r,1,site_name_item)
            table.setItem(r,2,QTableWidgetItem(uid or ""))
            # 카테고리 표시
            cat_info = self._site_categories.get(key, {})
            cat_text = ""
            if cat_info.get("main") and cat_info.get("sub"):
                cat_text = f"{cat_info['main']} > {cat_info['sub']}"
            elif cat_info.get("main"):
                cat_text = cat_info['main']
            table.setItem(r,3,QTableWidgetItem(cat_text))
        left.addWidget(table, 1)
        
        root.addWidget(left_widget, 1)
        
        # 오른쪽 사이드바 (카테고리 / 즐겨찾기) - 업로드 테스트 스타일로 통일
        sidebar = QWidget()
        sidebar.setStyleSheet("""
            QWidget {
                background-color: rgba(255, 255, 255, 0.05);
                border-left: 1px solid rgba(255, 255, 255, 0.1);
            }
        """)
        sidebar.setFixedWidth(280)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 10, 10, 10)
        sidebar_layout.setSpacing(10)
        
        # 카테고리 섹션
        cat_group = QGroupBox("카테고리 설정")
        cat_group.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        cat_layout = QVBoxLayout(cat_group)
        cat_layout.setContentsMargins(10, 15, 10, 10)
        cat_layout.setSpacing(12)

        # 사이트 라벨 (가운데 정렬, 큰 글씨)
        self.siteLabel = QLabel("-")
        self.siteLabel.setAlignment(Qt.AlignCenter)
        self.siteLabel.setStyleSheet("""
            font-weight: bold;
            font-size: 18px;
            padding: 10px;
            color: #ffd6cf;
        """)
        cat_layout.addWidget(self.siteLabel)
        
        # 대분류 (가운데 정렬, 큰 글씨, 콜론 제거)
        main_label = QLabel("대분류")
        main_label.setAlignment(Qt.AlignCenter)
        main_label.setStyleSheet("font-size: 14px; color: #ffd6cf; padding: 5px;")
        cat_layout.addWidget(main_label)
        self.mainCat = QComboBox()
        self.mainCat.setMinimumHeight(35)
        cat_layout.addWidget(self.mainCat)
        
        # 소분류 (가운데 정렬, 큰 글씨, 콜론 제거)
        sub_label = QLabel("소분류")
        sub_label.setAlignment(Qt.AlignCenter)
        sub_label.setStyleSheet("font-size: 14px; color: #ffd6cf; padding: 5px;")
        cat_layout.addWidget(sub_label)
        self.subCat = QComboBox()
        self.subCat.setMinimumHeight(35)
        cat_layout.addWidget(self.subCat)
        
        sidebar_layout.addWidget(cat_group)
        
        # 즐겨찾기 섹션
        fav_group = QGroupBox("즐겨찾기")
        fav_group.setStyleSheet("font-weight: bold; font-size: 13px; padding-top: 10px;")
        fav_layout = QVBoxLayout(fav_group)
        fav_layout.setContentsMargins(10, 15, 10, 10)
        fav_layout.setSpacing(10)
        
        # 버튼 레이아웃 (로그인 점검 탭 스타일)
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        self.btnAdd = QPushButton("즐겨찾기 추가")
        self.btnDel = QPushButton("삭제")
        self.btnSaveFav = QPushButton("저장")
        
        # 로그인 점검 탭과 동일한 버튼 스타일 (QSS 기본 스타일 사용)
        # QSS에서 정의된 기본 버튼 스타일이 적용됨
        
        btn_layout.addWidget(self.btnAdd)
        btn_layout.addWidget(self.btnDel)
        btn_layout.addWidget(self.btnSaveFav)
        fav_layout.addLayout(btn_layout)
        
        self.catFav = QListWidget()
        self.catFav.setMinimumHeight(200)
        fav_layout.addWidget(self.catFav, 1)

        sidebar_layout.addWidget(fav_group, 1)
        sidebar_layout.addStretch()
        root.addWidget(sidebar, 0)

        # Events
        table.currentCellChanged.connect(self._on_row_changed)
        self.mainCat.currentTextChanged.connect(self._on_main_changed)
        self.mainCat.currentTextChanged.connect(self._on_category_changed)  # 카테고리 변경 시 저장
        self.subCat.currentTextChanged.connect(self._on_category_changed)  # 카테고리 변경 시 저장
        self.btnAdd.clicked.connect(self._on_add_fav)
        self.btnDel.clicked.connect(self._on_del_fav)
        self.btnSaveFav.clicked.connect(self._on_save_fav)
        self.catFav.itemDoubleClicked.connect(self._on_fav_double_clicked)  # 더블클릭으로 바로 적용

        self._on_row_changed(0,0,0,0)  # seed

        # Load existing favorites
        for it in self._favorites:
            self.catFav.addItem(QListWidgetItem(it))

    def _on_row_changed(self, cr, cc, pr, pc):
        r = self.table.currentRow()
        if r < 0 and self.table.rowCount() > 0:
            r = 0
        site = self.table.item(r,1).text() if r>=0 else ""
        self._current_site = site
        self.siteLabel.setText(site if site else "-")

        self.mainCat.blockSignals(True)
        self.subCat.blockSignals(True)
        self.mainCat.clear(); self.subCat.clear()

        if site and site in CATEGORIES:
            mains = list(CATEGORIES[site].keys())
            self.mainCat.addItems(mains)
            
            # 저장된 카테고리 복원
            saved_cat = self._site_categories.get(site, {})
            saved_main = saved_cat.get("main", "")
            saved_sub = saved_cat.get("sub", "")
            
            if saved_main and saved_main in mains:
                self.mainCat.setCurrentText(saved_main)
                if saved_main in CATEGORIES[site]:
                    subs = CATEGORIES[site][saved_main]
                    self.subCat.addItems(subs)
                    if saved_sub and saved_sub in subs:
                        self.subCat.setCurrentText(saved_sub)
            elif mains:
                self.subCat.addItems(CATEGORIES[site][mains[0]])
        
        self.mainCat.blockSignals(False)
        self.subCat.blockSignals(False)
        
        # 테이블에 카테고리 표시 업데이트
        self._update_table_category_display(r)

    def _on_main_changed(self, t):
        self.subCat.clear()
        if self._current_site and self._current_site in CATEGORIES and t in CATEGORIES[self._current_site]:
            self.subCat.addItems(CATEGORIES[self._current_site][t])
            # 저장된 소분류 복원
            saved_cat = self._site_categories.get(self._current_site, {})
            saved_sub = saved_cat.get("sub", "")
            if saved_sub and saved_sub in CATEGORIES[self._current_site][t]:
                self.subCat.setCurrentText(saved_sub)
    
    def _on_category_changed(self):
        """카테고리 변경 시 자동 저장"""
        if not self._current_site:
            return
        main = self.mainCat.currentText() if self.mainCat.count() > 0 else ""
        sub = self.subCat.currentText() if self.subCat.count() > 0 else ""
        if main:
            self._site_categories[self._current_site] = {"main": main, "sub": sub}
            save_site_categories_yaml(self._site_categories)
            # 테이블 업데이트
            r = self.table.currentRow()
            self._update_table_category_display(r)
    
    def _update_table_category_display(self, row):
        """테이블의 카테고리 표시 업데이트"""
        if row < 0 or row >= self.table.rowCount():
            return
        site = self.table.item(row, 1).text() if self.table.item(row, 1) else ""
        if site:
            cat_info = self._site_categories.get(site, {})
            cat_text = ""
            if cat_info.get("main") and cat_info.get("sub"):
                cat_text = f"{cat_info['main']} > {cat_info['sub']}"
            elif cat_info.get("main"):
                cat_text = cat_info['main']
            if self.table.item(row, 3):
                self.table.item(row, 3).setText(cat_text)
            else:
                self.table.setItem(row, 3, QTableWidgetItem(cat_text))

    def _on_add_fav(self):
        site = self._current_site or ""
        main = self.mainCat.currentText().strip() if self.mainCat.count()>0 else ""
        sub = self.subCat.currentText().strip() if self.subCat.count()>0 else ""
        if not site or not main or not sub: return
        it = f"{site} / {main} / {sub}"
        # avoid duplicate
        for i in range(self.catFav.count()):
            if self.catFav.item(i).text() == it: return
        self.catFav.addItem(QListWidgetItem(it))

    def _on_del_fav(self):
        r=self.catFav.currentRow()
        if r>=0: self.catFav.takeItem(r)

    def _on_save_fav(self):
        out=[self.catFav.item(i).text() for i in range(self.catFav.count())]
        save_favorites_yaml(out)
    
    def _on_fav_double_clicked(self, item):
        """즐겨찾기 더블클릭 시 해당 카테고리로 바로 적용 및 저장"""
        text = item.text()
        # 형식: "사이트명 / 대분류 / 소분류"
        parts = text.split(" / ")
        if len(parts) == 3:
            site_name, main_cat, sub_cat = parts
            
            # 현재 선택된 사이트와 일치하는지 확인
            if site_name == self._current_site:
                # 대분류 설정
                if main_cat in [self.mainCat.itemText(i) for i in range(self.mainCat.count())]:
                    self.mainCat.setCurrentText(main_cat)
                    # 소분류 설정
                    if sub_cat in [self.subCat.itemText(i) for i in range(self.subCat.count())]:
                        self.subCat.setCurrentText(sub_cat)
                        # 자동 저장됨 (_on_category_changed가 호출됨)
                        return
            
            # 다른 사이트인 경우 해당 사이트로 이동
            for r in range(self.table.rowCount()):
                if self.table.item(r, 1).text() == site_name:
                    self.table.setCurrentCell(r, 1)
                    # 사이트 변경 후 카테고리 설정
                    from PySide6.QtCore import QTimer
                    def apply_category():
                        if main_cat in [self.mainCat.itemText(i) for i in range(self.mainCat.count())]:
                            self.mainCat.setCurrentText(main_cat)
                            if sub_cat in [self.subCat.itemText(i) for i in range(self.subCat.count())]:
                                self.subCat.setCurrentText(sub_cat)
                    QTimer.singleShot(100, apply_category)  # 약간의 지연 후 적용
                    break

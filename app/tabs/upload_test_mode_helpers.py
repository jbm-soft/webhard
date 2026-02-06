"""Upload test tab helper functions for test mode defaults and snapshots."""

import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap


def apply_test_mode_defaults(tab, force: bool = False):
    """Populate UploadTestTab fields with temporary placeholders for test mode."""
    default_title = f"[테스트] 자동 점검 {tab.__class__.__name__}"
    default_keyword = "자동점검"
    default_content = (
        "이 내용은 자동 점검용 임시 문구입니다.\n"
        "폼 입력이 제대로 채워지는지 확인하기 위한 테스트 메시지입니다."
    )

    if force:
        tab.selected_files.clear()
        file_list_widget = getattr(tab, "file_list", None)
        if file_list_widget:
            file_list_widget.clear()
        snapshot_label = getattr(tab, "snapshot_preview", None)
        if snapshot_label:
            snapshot_label.clear()
        tab.snapshot_path = None

    title_widget = getattr(tab, "title_input", None)
    if title_widget and (force or not title_widget.text().strip()):
        title_widget.setText(default_title)

    keyword_widget = getattr(tab, "keyword_input", None)
    if keyword_widget and (force or not keyword_widget.text().strip()):
        keyword_widget.setText(default_keyword)

    content_widget = getattr(tab, "content_text", None)
    if content_widget and (force or not content_widget.toPlainText().strip()):
        content_widget.setPlainText(default_content)

    # 테스트 모드용 파일 경로: D:\001_test\small_2025.mp4
    test_video = Path("D:/001_test/small_2025.mp4")
    if test_video.exists():
        video_path = str(test_video)
        if video_path not in tab.selected_files:
            tab.selected_files.append(video_path)
        else:
            tab.selected_files = [p for p in tab.selected_files if p != video_path]
            tab.selected_files.append(video_path)
            remove_fn = getattr(tab, "_remove_file_item_by_path", None)
            if remove_fn:
                remove_fn(video_path)
        add_fn = getattr(tab, "_add_file_to_list", None)
        if add_fn:
            add_fn(video_path, display_name="small_2025.mp4 (테스트)")
        auto_generate_snapshot(tab, video_path)
    else:
        # 대안: assets/small.mp4 시도
        assets_video = Path(__file__).resolve().parents[1] / "assets" / "small.mp4"
        if assets_video.exists():
            video_path = str(assets_video)
            if video_path not in tab.selected_files:
                tab.selected_files.append(video_path)
            else:
                tab.selected_files = [p for p in tab.selected_files if p != video_path]
                tab.selected_files.append(video_path)
                remove_fn = getattr(tab, "_remove_file_item_by_path", None)
                if remove_fn:
                    remove_fn(video_path)
            add_fn = getattr(tab, "_add_file_to_list", None)
            if add_fn:
                add_fn(video_path, display_name="small.mp4 (assets)")
            auto_generate_snapshot(tab, video_path)
        else:
            log_widget = getattr(tab, "log_text", None)
            if log_widget:
                log_widget.append("[테스트 모드] ⚠️ D:/001_test/small_2025.mp4 파일을 찾을 수 없습니다. 수동으로 파일을 선택해주세요.")


def auto_generate_snapshot(tab, video_path: str, cols: int = 2, rows: int = 3):
    """Generate a snapshot grid from the provided video and update preview widget."""
    # 설정값 읽기
    from app.core.site_config import load_config
    config = load_config()
    settings_a = config.get('settings_a', {})
    
    # 스냅샷 생성 금지 확인
    if settings_a.get('snapshot_disabled', False):
        log_widget = getattr(tab, "log_text", None)
        if log_widget:
            log_widget.append("[테스트 모드] ⚠️ 스냅샷 생성이 금지되어 있습니다. (설정 A 확인)")
        return
    
    if not os.path.exists(video_path):
        return

    # 설정값 우선, 없으면 파라미터 값 사용
    cols = settings_a.get('snap_cols', cols)
    rows = settings_a.get('snap_rows', rows)

    try:
        from app.tabs.upload_test_tab import create_video_snapshot_grid  # lazy import to avoid cycle
        snapshot_path = create_video_snapshot_grid(video_path, cols, rows)
    except Exception as err:  # pragma: no cover - defensive logging
        log_widget = getattr(tab, "log_text", None)
        if log_widget:
            log_widget.append(f"[테스트 모드] ⚠️ 스냅샷 생성 실패: {err}")
        return

    if not snapshot_path:
        log_widget = getattr(tab, "log_text", None)
        if log_widget:
            log_widget.append("[테스트 모드] ⚠️ 스냅샷을 생성하지 못했습니다.")
        return

    tab.snapshot_path = snapshot_path
    snapshot_label = getattr(tab, "snapshot_preview", None)
    if snapshot_label and os.path.exists(snapshot_path):
        pixmap = QPixmap(snapshot_path)
        scaled = pixmap.scaled(snapshot_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        snapshot_label.setPixmap(scaled)

    log_widget = getattr(tab, "log_text", None)
    if log_widget:
        log_widget.append(f"[테스트 모드] ✅ 스냅샷 자동 생성: {snapshot_path}")

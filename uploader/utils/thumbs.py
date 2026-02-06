# -*- coding: utf-8 -*-
from __future__ import annotations
import os, subprocess, tempfile
from typing import List, Optional

def _has_ffmpeg() -> bool:
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=False)
        return True
    except Exception:
        return False

def make_thumbs(video_path: str, out_dir: Optional[str]=None, shots: int=4) -> List[str]:
    """
    동영상에서 썸네일 shots장 생성. ffmpeg 우선, 없으면 OpenCV fallback.
    반환: 생성된 이미지 경로 리스트
    """
    os.makedirs(out_dir or tempfile.gettempdir(), exist_ok=True)
    out_dir = out_dir or tempfile.gettempdir()
    thumbs: List[str] = []

    if _has_ffmpeg():
        probe = subprocess.run(
            ["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",video_path],
            capture_output=True, text=True
        )
        try:
            dur = float(probe.stdout.strip())
        except Exception:
            dur = 0.0
        stamps = [max(0.0, dur*(i+1)/(shots+1)) for i in range(shots)] if dur > 0 else [i*3 for i in range(shots)]
        for idx, t in enumerate(stamps, start=1):
            outp = os.path.join(out_dir, f"thumb_{idx:02d}.jpg")
            subprocess.run(["ffmpeg","-y","-ss",str(t),"-i",video_path,"-frames:v","1",outp], capture_output=True)
            if os.path.exists(outp): thumbs.append(outp)
        return thumbs

    # OpenCV fallback
    try:
        import cv2  # type: ignore
        cap = cv2.VideoCapture(video_path)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if total <= 0:
            return []
        step = max(1, total//(shots+1))
        for i in range(1, shots+1):
            cap.set(cv2.CAP_PROP_POS_FRAMES, i*step)
            ok, frame = cap.read()
            if ok:
                outp = os.path.join(out_dir, f"thumb_{i:02d}.jpg")
                cv2.imwrite(outp, frame)
                thumbs.append(outp)
        cap.release()
    except Exception:
        pass
    return thumbs

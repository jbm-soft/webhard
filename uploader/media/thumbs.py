# -*- coding: utf-8 -*-
import os, subprocess, tempfile, base64, io
from typing import Optional
from PIL import Image
from uploader.common.constants import FFMPEG_PATH
def _run_ffmpeg(args):
    exe = FFMPEG_PATH or "ffmpeg"
    cmd = [exe] + args
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
def make_contact_sheet(video_path: str, columns: int = 3, rows: int = 2, width: int = 1200) -> Optional[str]:
    if not os.path.isfile(video_path):
        return None
    tmpdir = tempfile.mkdtemp(prefix="mf_thumb_")
    jpgs = []
    try:
        count = columns * rows
        out_pattern = os.path.join(tmpdir, "shot_%02d.jpg")
        _run_ffmpeg(["-y", "-i", video_path, "-vf", f"fps=1", "-vframes", str(count), out_pattern])
        for i in range(1, count+1):
            p = os.path.join(tmpdir, f"shot_{i:02d}.jpg")
            if os.path.exists(p):
                jpgs.append(Image.open(p))
        if not jpgs:
            return None
        tile_w = width // columns
        tile_h = int(tile_w * 9 / 16)
        tiles = [im.resize((tile_w, tile_h)) for im in jpgs[:count]]
        sheet = Image.new("RGB", (tile_w*columns, tile_h*rows), (20,20,20))
        idx = 0
        for r in range(rows):
            for c in range(columns):
                if idx < len(tiles):
                    sheet.paste(tiles[idx], (c*tile_w, r*tile_h))
                    idx += 1
        buf = io.BytesIO()
        sheet.save(buf, format="JPEG", quality=85)
        import base64
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    finally:
        pass

# -*- coding: utf-8 -*-
import os

ACCOUNTS = {
    "megafile": {"url": "https://www.megafile.co.kr", "id": "dkfvkrh09", "pw": "dkfvkrh09"},
    "smartfile": {"url": "http://smartfile.co.kr", "id": "asas5525@naver.com", "pw": "asas1122!!"},
    "bigfile": {"url": "http://www.bigfile.co.kr", "id": "dhong3737", "pw": "dhong3737"},
    "filecity": {"url": "https://www.filecity.co.kr", "id": "dhong3737", "pw": "dhong3737"},
    "me2disk": {"url": "http://me2disk.com", "id": "asas5525", "pw": "asas5525"},
    "filejo": {"url": "http://www.filejo.com", "id": "dhong3737", "pw": "aa8426!!"},
    "sharebox": {"url": "http://sharebox.co.kr", "id": "dhong3737", "pw": "dhong37377"},
    "filesun": {"url": "http://www.filesun.com", "id": "qwqw6636", "pw": "qwqw1122!!"},
    "filecast": {"url": "", "id": "dhong3737@naver.com", "pw": "dhong37377"},
    "filemong": {"url": "https://filemong.com/", "id": "qwqw6636", "pw": "qwqw1122!!"},
    "filestar": {"url": "https://filestar.co.kr/", "id": "dhong3737@naver.com", "pw": "dhong37377"},
}

MEGAFILE_CATEGORIES = {
    "영화": ["일반", "고화질", "시리즈"],
    "드라마": ["국내", "해외"],
    "애니": ["TV", "극장판"],
    "유틸": ["일반", "이미지", "문서"],
    "음악": ["국내", "해외"],
    "게임": ["온라인", "패키지"],
    "만화": ["스캔", "웹툰"],
    "성인": ["일반 이미지", "만화", "영상"]
}

FFMPEG_PATH = None
BASE_PROFILE_DIR = os.path.abspath("./chrome_profile_base")
DOM_TIMEOUT = 15
SHORT_TIMEOUT = 6
LONG_TIMEOUT = 30

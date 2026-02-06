
from .megafile import MegafileAdapter
from .stubs import (
    BigfileAdapter, SmartfileAdapter, FilecityAdapter, Me2DiskAdapter,
    FilejoAdapter, ShareboxAdapter, FilesunAdapter, FilecastAdapter,
    FilemongAdapter, FilestarAdapter, SsadafileAdapter, YesfileAdapter
)

SITE_REGISTRY = {
    "megafile": MegafileAdapter,
    "bigfile": BigfileAdapter,
    "smartfile": SmartfileAdapter,
    "filecity": FilecityAdapter,
    "me2disk": Me2DiskAdapter,
    "filejo": FilejoAdapter,
    "sharebox": ShareboxAdapter,
    "filesun": FilesunAdapter,
    "filecast": FilecastAdapter,
    "filemong": FilemongAdapter,
    "filestar": FilestarAdapter,
    "ssadafile": SsadafileAdapter,
    "yesfile": YesfileAdapter,
}


from .base import SiteAdapter

class _Stub(SiteAdapter):
    def open_home(self): return False
    def login(self, uid, pw): return False
    def go_write(self): return False
    def set_category(self, parent_value, child_value): return False
    def set_title_content(self, title, content_html): return False

class BigfileAdapter(_Stub): NAME="bigfile"; BASE_URL="http://www.bigfile.co.kr/"
class SmartfileAdapter(_Stub): NAME="smartfile"; BASE_URL="http://smartfile.co.kr/"
class FilecityAdapter(_Stub): NAME="filecity"; BASE_URL="https://www.filecity.co.kr/"
class Me2DiskAdapter(_Stub): NAME="me2disk"; BASE_URL="http://me2disk.com/"
class FilejoAdapter(_Stub): NAME="filejo"; BASE_URL="http://www.filejo.com/"
class ShareboxAdapter(_Stub): NAME="sharebox"; BASE_URL="http://sharebox.co.kr/"
class FilesunAdapter(_Stub): NAME="filesun"; BASE_URL="http://www.filesun.com/"
class FilecastAdapter(_Stub): NAME="filecast"; BASE_URL="https://filecast.co.kr/"
class FilemongAdapter(_Stub): NAME="filemong"; BASE_URL="https://filemong.com/"
class FilestarAdapter(_Stub): NAME="filestar"; BASE_URL="https://filestar.co.kr/"
class SsadafileAdapter(_Stub): NAME="ssadafile"; BASE_URL="https://ssadafile.com/"
class YesfileAdapter(_Stub): NAME="yesfile"; BASE_URL="https://www.yesfile.com/"

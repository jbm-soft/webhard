import subprocess
import sys
from pathlib import Path

# v6 폴더의 배포 스크립트 실행
v6_path = Path("C:/webhard-uploader-v6/build_deployment_fixed.py")
if v6_path.exists():
    print(f"배포 스크립트 실행: {v6_path}")
    result = subprocess.run([sys.executable, str(v6_path)], cwd=str(v6_path.parent))
    sys.exit(result.returncode)
else:
    print(f"파일을 찾을 수 없습니다: {v6_path}")
    sys.exit(1)

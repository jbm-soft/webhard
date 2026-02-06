"""v6 폴더 배포 스크립트 실행"""
import subprocess
import sys
import os
from pathlib import Path

# v6 폴더 경로
v6_dir = Path("C:/webhard-uploader-v6")
deploy_script = v6_dir / "build_deployment_fixed.py"

if not deploy_script.exists():
    print(f"❌ 배포 스크립트를 찾을 수 없습니다: {deploy_script}")
    sys.exit(1)

print(f"✅ 배포 스크립트 발견: {deploy_script}")
print(f"📂 작업 디렉토리: {v6_dir}")
print("🚀 배포 시작...\n")

# v6 폴더로 이동하여 스크립트 실행
os.chdir(str(v6_dir))
result = subprocess.run([sys.executable, str(deploy_script)], cwd=str(v6_dir))

sys.exit(result.returncode)

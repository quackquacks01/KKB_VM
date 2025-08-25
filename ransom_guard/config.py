# config.py
import os
from pathlib import Path

# 감시할 폴더
HOME = str(Path.home())
WATCH_DIRS = [
    os.path.join(HOME, "Desktop"),
    os.path.join(HOME, "Downloads"),
    os.path.join(HOME, "Documents"),
]

# 의심 대상 확장자
EXT_BLACKLIST = {".ryk", ".locked", ".enc"}

# 임계치 (예민정도에 따라 숫자 조정 가능)
BURST_FILES_PER_SEC = 20    # 1초에 20개 이상 변경되면 경고
RENAME_BURST_PER_SEC = 15   # 1초에 15개 이상 rename이면 경고
ENTROPY_MIN_ENCRYPTED = 7.0 # 이 이상이면 암호화 의심

# 동작 (로컬 안전 테스트면 False 유지)
AUTO_QUARANTINE = False     # 의심 프로그램 종료 시도

# 로그 파일 위치
CSV_LOG = "./rg_events.csv"
JSONL_LOG = "./rg_events.jsonl"
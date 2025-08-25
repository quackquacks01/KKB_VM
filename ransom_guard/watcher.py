# watcher.py
import os
from watchdog.events import FileSystemEventHandler
from utils import BurstCounter, EventLogger, file_entropy, now_str

# 의심스러운 이벤트 탐지하는 클래스
class GuardHandler(FileSystemEventHandler):
    def __init__(self, cfg, logger):
        super().__init__()
        self.cfg = cfg
        self.log = logger

        # 일단 설정값부터 로드
        self.ext_black = set(cfg["EXT_BLACKLIST"])
        self.ent_min = float(cfg["ENTROPY_MIN_ENCRYPTED"])
        self.auto_quar = bool(cfg["AUTO_QUARANTINE"])

        # BurstCounter 1초 단위로 초기화
        # BurstCounter란? 폭주 상황 감지기!
        self.events_per_sec = BurstCounter(1.0)
        self.renames_per_sec = BurstCounter(1.0)
        self.burst_limit = int(cfg["BURST_FILES_PER_SEC"])
        self.rename_limit = int(cfg["RENAME_BURST_PER_SEC"])

        print("[INFO]", "감시 시작:", ", ".join(cfg["WATCH_DIRS"]))
        print("[INFO]", "auto_quarantine:", self.auto_quar)

    # 파일 검사, 경고 조건 확인하고 기록 및 출력
    def _handle(self, event_type, path, is_rename=False):
        if not os.path.isfile(path):
            return
        reasons = []
        action = "allow"
        ext = os.path.splitext(path)[1].lower()

        # 의심되는 확장자
        if ext in self.ext_black:
            reasons.append(f"black_ext:{ext}")

        # Burst
        cnt = self.renames_per_sec.add() if is_rename else self.events_per_sec.add()
        if (is_rename and cnt >= self.rename_limit) or (not is_rename and cnt >= self.burst_limit):
            reasons.append(f"burst:{cnt}/sec")

        # created/modified 엔트로피
        ent = None
        if event_type in ("created", "modified"):
            ent = file_entropy(path)
            if ent >= self.ent_min:
                reasons.append(f"entropy:{ent:.2f}")

        # 실행!
        if reasons:
            action = "alert"

        # 기록 및 출력
        self.log.log(event_type, path, entropy=ent, action=action, reason="|".join(reasons))
        print(f"[{now_str()}] {event_type.upper()} :: {path}")
        if reasons:
            print("  - reason:", ", ".join(reasons))
            print("  - action:", action)

    # 파일 생성
    def on_created(self, e):
        if not e.is_directory: self._handle("created", e.src_path, is_rename=False)

    # 파일 수정
    def on_modified(self, e):
        if not e.is_directory: self._handle("modified", e.src_path, is_rename=False)

    # 파일 삭제
    def on_deleted(self, e):
        if not e.is_directory: self._handle("deleted", e.src_path, is_rename=False)

    # 파일 이름 변경
    def on_moved(self, e):
        if not e.is_directory: self._handle("renamed", e.dest_path, is_rename=True)

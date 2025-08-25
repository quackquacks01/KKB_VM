# main.py
import os, time
from watchdog.observers import Observer
import config
from utils import EventLogger
from watcher import GuardHandler

def as_cfg():
    # config 모듈 모아서 dict로 변환
    return {
        "WATCH_DIRS": [d for d in config.WATCH_DIRS if os.path.isdir(d)],
        "EXT_BLACKLIST": config.EXT_BLACKLIST,
        "BURST_FILES_PER_SEC": config.BURST_FILES_PER_SEC,
        "RENAME_BURST_PER_SEC": config.RENAME_BURST_PER_SEC,
        "ENTROPY_MIN_ENCRYPTED": config.ENTROPY_MIN_ENCRYPTED,
        "AUTO_QUARANTINE": config.AUTO_QUARANTINE,
        "CSV_LOG": config.CSV_LOG,
        "JSONL_LOG": config.JSONL_LOG,
    }

def main():
    cfg = as_cfg()
    if not cfg["WATCH_DIRS"]:
        print("[ERR] 감시할 폴더가 없습니다. config.WATCH_DIRS를 확인하세요.")
        return

    # 이벤트 기록기 / 이벤트 처리 핸들러
    logger = EventLogger(cfg["CSV_LOG"], cfg["JSONL_LOG"])
    handler = GuardHandler(cfg, logger)

    # 감시자 생성 / 핸들러 연결
    observers = []
    for d in cfg["WATCH_DIRS"]:
        ob = Observer()
        ob.schedule(handler, d, recursive=True)
        ob.start()
        observers.append(ob)

    print("[INFO] 종료: Ctrl+C")
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        print("\n[INFO] 정리 중…")
    finally:
        for ob in observers: ob.stop()
        for ob in observers: ob.join()
        print("[INFO] 종료 완료")

if __name__ == "__main__":
    main()

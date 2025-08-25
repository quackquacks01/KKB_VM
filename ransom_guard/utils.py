# utils.py
import os, time, math, json, csv
from collections import deque, Counter
from datetime import datetime

# 현재 시각 문자열
def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 엔트로피 값이 높을수록 암호화된 파일 확률 up
def file_entropy(path, max_bytes=256*1024):
    try:
        with open(path, "rb") as f:
            data = f.read(max_bytes)
        if not data:
            return 0.0
        counts = Counter(data)
        total = len(data)
        ent = 0.0
        for c in counts.values():
            p = c / total
            ent -= p * math.log2(p) # 단순 공식
        return ent
    except Exception:
        return 0.0

# 이벤트 발생 횟수 세는 함수
class BurstCounter:
    def __init__(self, window_sec=1.0):
        self.window = window_sec
        self.q = deque()
    def add(self): # 발생 기록
        t = time.time()
        self.q.append(t)
        self._trim()
        return len(self.q)
    def _trim(self): # 오래된 거 버리는 용
        t = time.time()
        while self.q and (t - self.q[0]) > self.window:
            self.q.popleft()
    def count(self): # 현재 이벤트 개수 반환
        self._trim()
        return len(self.q)

# CSV, JSONL 파일로 기록
class EventLogger:
    def __init__(self, csv_path, jsonl_path):
        self.csv_path = csv_path
        self.jsonl_path = jsonl_path
        self._init_csv()
    def _init_csv(self):
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["time","event","file","entropy","action","reason"])
    def log(self, event, file, entropy=None, action="", reason=""):
        row = {
            "time": now_str(),
            "event": event,
            "file": file,
            "entropy": f"{entropy:.2f}" if entropy is not None else "",
            "action": action,
            "reason": reason
        }
        try:
            with open(self.csv_path, "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([row[k] for k in ["time","event","file","entropy","action","reason"]])
        except: pass # 기록 못하면 그냥 pass하게 간단 설계
        try:
            with open(self.jsonl_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        except: pass # 기록 못하면 그냥 pass하게 간단 설계

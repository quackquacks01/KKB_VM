# 보고서 7.2 4) 헤더 역산 (known plaintext)
# XOR 아닌 RC4, AES-CTR, AES-CFB로 첫 시도

from pathlib import Path
import hashlib
from Crypto.Cipher import AES, ARC4
from Crypto.Util import Counter

# 실제 데이터에서 추출
hexdata = "11D1665CFAB6FE29589E8E01E86EBD9159764110E390110DA1729F84C006C81B365FC642736A9177935A0263CA7BB3EFA1C3"
data = bytes.fromhex(hexdata)
keystr = "d8975c4d-19f9-4182-9794-ddea001be5a5"

def sha256(b): 
    return hashlib.sha256(b).digest()

# GUID -> SHA256
km = sha256(keystr.encode())   

# 가설 설정
iv0    = b"\x00"*16 # 디폴트
ivhead = (data[:16]+b"\x00"*16)[:16] # 맨 앞 ver
ivtail = (data[-16:]+b"\x00"*16)[:16] # 맨 뒤 ver

# XOR이라면 바로 가능하지만, 키·모드 등이 얽혀있어 밑의 탐색 가정을 수행해야 함
# 읽을 수 있는지 없는지 판단 (FLAG, 텍스트 등)
def plausible(b: bytes) -> bool:
    if b.startswith(b'%PDF-') or b.startswith(b'PK\x03\x04') or b.startswith(b'\x89PNG'):
        return True
    t = b[:120]
    ascii_ratio = sum(32 <= x <= 126 or x in (9,10,13) for x in t)/max(1,len(t))
    return ascii_ratio > 0.85 or b"FLAG" in b or b"Flag" in b

outs = []

# RC4
outs.append(("RC4-SHA256", ARC4.new(km[:16]).decrypt(data)))

# AES-CTR 
for name,iv in [("zeroIV",iv0),("headIV",ivhead),("tailIV",ivtail)]:
    ctr = Counter.new(128, initial_value=int.from_bytes(iv,"big"))
    outs.append((f"AES-CTR-{name}", AES.new(km[:16], AES.MODE_CTR, counter=ctr).decrypt(data)))

# AES-CFB 
for name,iv in [("zeroIV",iv0),("headIV",ivhead),("tailIV",ivtail)]:
    outs.append((f"AES-CFB-{name}", AES.new(km[:16], AES.MODE_CFB, iv=iv, segment_size=128).decrypt(data)))

for tag,buf in outs:
    if plausible(buf):
        Path(f"C:/Export/{tag}.dec").write_bytes(buf)
        print("[+] candidate:", tag)
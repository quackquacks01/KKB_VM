# 보고서 7.2 1) 단일 바이트 XOR (SHA256 첫 바이트) 코드
# 쉬운 버전으로 짠 코드

from pathlib import Path
import hashlib

# 랜섬노트 Recovery Key (GUID)
key_str = "d8975c4d-19f9-4182-9794-ddea001be5a5"

# GUID -> SHA256 / 첫 1 바이트 추출
key_byte = hashlib.sha256(key_str.encode()).digest()[0]

enc_file = Path(r"C:\Analysis\Evidence\FLAG.txt.ryk")
out_file = Path(r"C:\Analysis\Output\FLAG_decrypted.txt")

# 파일 전체에 단일 바이트 XOR 적용
data = enc_file.read_bytes()
dec = bytes([b ^ key_byte for b in data])
out_file.write_bytes(dec)

print("복호화 완료:", out_file)
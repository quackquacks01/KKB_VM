# 보고서 7.2 2) GUID 문자열 순환 XOR 코드

import argparse
from itertools import cycle

def xor_cipher(in_path: str, out_path: str, key: str) -> None:
    # GUID -> byte
    key_bytes = key.encode("utf-8")
    if not key_bytes:
        raise ValueError("Key must not be empty")

    with open(in_path, "rb") as fin, open(out_path, "wb") as fout:
        # 순환 환경 생성 및 적용
        for chunk in iter(lambda: fin.read(8192), b""):
            xored = bytes(b ^ k for b, k in zip(chunk, cycle(key_bytes)))
            fout.write(xored)

# 실행 함수
def main():
    p = argparse.ArgumentParser(description="XOR file encrypt/decrypt")
    p.add_argument("--in", dest="in_path", required=True, help="input file")
    p.add_argument("--out", dest="out_path", required=True, help="output file")
    p.add_argument("--key", required=True, help="encryption/decryption key (string)")
    args = p.parse_args()
    xor_cipher(args.in_path, args.out_path, args.key)

if __name__ == "__main__":
    main()
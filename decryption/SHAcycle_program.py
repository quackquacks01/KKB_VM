# 보고서 7.2 3) SHA256 전체(32바이트) 순환 XOR
# program 구현 시도

import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import hashlib
from itertools import cycle

def decrypt_file():
    path = filedialog.askopenfilename(title="암호화 파일 선택", filetypes=[("RYK files","*.ryk")])
    if not path: return

    # 키 생성
    key_str = "d8975c4d-19f9-4182-9794-ddea001be5a5"
    key_bytes = hashlib.sha256(key_str.encode()).digest()

    # 순환 XOR
    data = Path(path).read_bytes()
    dec = bytes([b ^ k for b, k in zip(data, cycle(key_bytes))])

    out_path = Path(path).with_suffix(".decrypted.txt")
    out_path.write_bytes(dec)
    messagebox.showinfo("완료", f"복호화 결과 저장됨:\n{out_path}")

root = tk.Tk()
root.title("RYK Decryptor")
tk.Button(root, text="복호화 실행", command=decrypt_file).pack(padx=20, pady=20)
root.mainloop()

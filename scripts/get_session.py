#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "cryptography>=51.0.0",
# ]
# ///
import sqlite3, shutil, subprocess
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

shutil.copy(
	Path.home() / "Library/Application Support/Arc/User Data/Default/Cookies",
    "/tmp/Cookies.db"
)

key_pw = subprocess.check_output(
    ["security", "find-generic-password", "-w", "-s", "Arc Safe Storage"],
    text=True
).strip().encode()

kdf = PBKDF2HMAC(algorithm=hashes.SHA1(), length=16, salt=b"saltysalt", iterations=1003)
key = kdf.derive(key_pw)

conn = sqlite3.connect("/tmp/Cookies.db")
cur = conn.execute(
    "SELECT name, encrypted_value FROM cookies WHERE host_key LIKE ?",
    ("%adventofcode.com%",)
)

enc = next(enc for name, enc in cur.fetchall() if name == "session")

iv = b" " * 16
cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
decryptor = cipher.decryptor()
decrypted = decryptor.update(enc[3:]) + decryptor.finalize()
decrypted = decrypted[:-decrypted[-1]]
value = decrypted[32:]
print(value.decode())

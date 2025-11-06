#!/usr/bin/env python3
import os
import json
import shutil
from datetime import datetime
from hashlib import md5

# ---------------- CONFIG ----------------
DOWNLOAD_DIR = "pdf_downloads"
UPLOAD_HISTORY = "upload_history.json"
BATCH_DIR = "Upload_Batches"
SOURCE_NAME = "OJK"   # ubah sesuai sumber (OJK, BI, dll)
MAX_NAME_LEN = 150    # batas panjang nama file
# ----------------------------------------

def to_long_path(path: str) -> str:
    """Tambahkan prefix \\?\ agar Windows bisa handle path > 260 karakter."""
    if os.name == "nt" and not path.startswith("\\\\?\\"):
        return "\\\\?\\" + os.path.abspath(path)
    return os.path.abspath(path)

def shorten_name(filename: str, maxlen: int = MAX_NAME_LEN) -> str:
    """Potong nama file panjang dan tambahkan hash unik biar gak bentrok."""
    name, ext = os.path.splitext(filename)
    if len(name) > maxlen:
        h = md5(name.encode()).hexdigest()[:6]
        name = name[:maxlen] + "_" + h
    return name + ext

def batch_new_files():
    os.makedirs(BATCH_DIR, exist_ok=True)

    # 1️⃣ Load upload history
    uploaded = set()
    if os.path.exists(UPLOAD_HISTORY):
        try:
            with open(UPLOAD_HISTORY, "r", encoding="utf-8") as f:
                uploaded = set(json.load(f))
        except Exception:
            uploaded = set()

    # 2️⃣ Scan folder download
    if not os.path.exists(DOWNLOAD_DIR):
        print(f"❌ Folder {DOWNLOAD_DIR} tidak ditemukan.")
        return

    all_files = [f for f in os.listdir(DOWNLOAD_DIR) if f.lower().endswith(".pdf")]

    # 3️⃣ Filter file baru
    new_files = [f for f in all_files if f not in uploaded]
    if not new_files:
        print("✅ Tidak ada file baru untuk batch berikutnya.")
        return

    # 4️⃣ Buat folder batch baru
    batch_name = f"{SOURCE_NAME}_batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    batch_path = os.path.join(BATCH_DIR, batch_name)
    os.makedirs(batch_path, exist_ok=True)

    print(f"\n📦 Membuat batch baru: {batch_name}")
    print(f"📁 Lokasi: {batch_path}\n")

    # 5️⃣ Copy / link file baru
    for f in new_files:
        src = to_long_path(os.path.join(DOWNLOAD_DIR, f))
        short_name = shorten_name(f)
        dst = to_long_path(os.path.join(batch_path, short_name))

        try:
            os.link(src, dst)
            print(f"🔗 Linked: {f}")
        except Exception as e1:
            try:
                shutil.copy2(src, dst)
                print(f"📄 Copied: {f}")
            except Exception as e2:
                print(f"❌ Gagal copy {f}")
                print(f"   Alasan: {e2}")
                continue

        uploaded.add(f)

    # 6️⃣ Update upload_history.json
    with open(UPLOAD_HISTORY, "w", encoding="utf-8") as f:
        json.dump(sorted(list(uploaded)), f, indent=2, ensure_ascii=False)

    print("\n✅ Selesai!")
    print(f"Total file baru: {len(new_files)}")
    print(f"Batch disimpan di: {batch_path}")

if __name__ == "__main__":
    batch_new_files()

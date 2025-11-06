#!/usr/bin/env python3
"""
clean_state.py
---------------------------------------
🧹 Utility script untuk membersihkan file `crawler_state.json`.

Fungsi utama:
✅ Menghapus duplikat URL di bagian "visited" & "queue"
✅ Menghapus URL kosong / None
✅ Membuat 1 file backup (crawler_state_backup.json)
✅ Menjaga data "downloaded" agar tetap aman
✅ Menampilkan laporan perubahan jumlah URL

File ini tidak mengubah atau menghapus PDF di folder download.
Aman dijalankan kapan saja untuk merapikan data state crawler.

Cara pakai:
> python clean_state.py
"""

import json
import os

# Nama file state & backup
STATE_FILE = "crawler_state.json"
BACKUP_FILE = "crawler_state_backup.json"

def clean_state():
    """Membersihkan crawler_state.json dari duplikat & URL kosong"""
    if not os.path.exists(STATE_FILE):
        print("❌ File crawler_state.json tidak ditemukan.")
        return

    # --- 1️⃣ Baca file & buat backup dulu ---
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        try:
            state = json.load(f)
        except json.JSONDecodeError:
            print("❌ Gagal membaca file JSON. Format mungkin rusak.")
            return

    with open(BACKUP_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    print(f"📦 Backup dibuat → {BACKUP_FILE}")

    # --- 2️⃣ Ambil struktur utama ---
    visited = state.get("visited", [])
    queue = state.get("queue", [])
    downloaded = state.get("downloaded", {})

    if not isinstance(visited, list):
        visited = []
    if not isinstance(queue, list):
        queue = []
    if not isinstance(downloaded, dict):
        downloaded = {}

    # --- 3️⃣ Hapus duplikat & URL kosong ---
    def clean_list(lst):
        seen = set()
        cleaned = []
        for url in lst:
            if url and isinstance(url, str):
                if url not in seen:
                    seen.add(url)
                    cleaned.append(url)
        return cleaned

    visited_clean = clean_list(visited)
    queue_clean = clean_list(queue)

    print(f"🧹 Visited: {len(visited)} → {len(visited_clean)} (hapus {len(visited)-len(visited_clean)})")
    print(f"🧹 Queue  : {len(queue)} → {len(queue_clean)} (hapus {len(queue)-len(queue_clean)})")

    # --- 4️⃣ Simpan ulang hasil bersih ---
    cleaned_state = {
        "visited": visited_clean,
        "queue": queue_clean,
        "downloaded": downloaded
    }

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(cleaned_state, f, indent=2, ensure_ascii=False)

    print("✅ crawler_state.json sudah dibersihkan & disimpan ulang!")
    print("💡 File PDF kamu tidak tersentuh — semua aman.")

if __name__ == "__main__":
    clean_state()

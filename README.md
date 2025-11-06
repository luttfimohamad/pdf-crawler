# 🧠 AIRES PDF Crawler

Automated web crawler and PDF downloader built by **PT AIRES Technology Indonesia** to collect, rename, translate, and organize public documents (e.g., from OJK, BI, or other websites).

---

## 🚀 Overview

This project automates:
- Crawling entire websites to find and download all **PDF files**
- Skipping already-downloaded or valid files
- Translating Indonesian filenames into **English**
- Validating corrupt/incomplete PDFs and retrying
- Saving state progress to resume later
- Cleaning duplicated URLs
- Grouping new files into upload batches for reporting or Google Drive uploads

---

## 📂 Project Structure

📦 aires-pdf-crawler/
├── pdf-crawler.py # Main crawler & downloader
├── clean_state.py # Clean duplicate/invalid URLs from crawler_state.json
├── batch_new_files.py # Create upload batches for new downloaded files
├── README.md # Project documentation (this file)
├── .gitignore # Ignore logs, JSON state, and downloaded files
└── requirements.txt # Required Python dependencies

---

## 🧩 Features

✅ **Smart PDF Crawling**
- Fully recursive website exploration  
- Detects and downloads all `.pdf` files  
- Skips existing valid files  

✅ **Automatic Filename Translation**
- Converts Indonesian filenames into English  
- Cleans special characters for cross-platform compatibility  

✅ **Download Recovery & Resume**
- Automatically saves progress in `crawler_state.json`  
- Can safely resume from last state after shutdown  

✅ **Corrupt File Check & Re-download**
- Validates file headers (`%PDF`)  
- Replaces invalid or incomplete downloads  

✅ **Batching for Uploads**
- Groups new files into batches under `/Upload_Batches/`  
- Keeps history in `upload_history.json`  
- Prevents duplicate uploads  

✅ **Lightweight Cleaning Tool**
- `clean_state.py` automatically removes duplicate URLs  
- Creates a backup before modifying `crawler_state.json`

---

## ⚙️ Installation

### 1️⃣ Prerequisites
- Python **3.9 or newer**
- Git (for cloning or uploading to GitHub)

### 2️⃣ Install dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```
(The second command installs the browser engine used for crawling.)


🕹️ Usage Guide
🐍 1. Run the crawler
Start crawling from a base URL (e.g., OJK or BI):

``` bash
python pdf-crawler.py https://www.ojk.go.id/
```

Optional parameters:
``` bash
--max 1000         # Limit number of pages to crawl (default 500)
--out my_folder    # Custom output directory
```

💡 Tips:
1. You can safely stop with Ctrl + C — progress will be saved.
2. Run again later to resume from the last state.

🧹 2. Clean crawler state
To clean duplicates and invalid URLs:
``` bash
python clean_state.py
```
Output example:
``` yaml
Copy code
📦 Backup dibuat → crawler_state_backup.json
🧹 Visited: 3200 → 3010 (hapus 190)
🧹 Queue  : 500 → 450 (hapus 50)
✅ crawler_state.json sudah dibersihkan & disimpan ulang!
```
Safe to run anytime — does not touch downloaded files.

📦 3. Batch new files for upload
Organize only new files into upload folders:

```bash
python batch_new_files.py
```

Example output:

``` yaml
Copy code
📦 Membuat batch baru: OJK_batch_20251020_132136
📁 Lokasi: Upload_Batches\OJK_batch_20251020_132136
✅ Selesai!
Total file baru: 1320
```
🗂️ Each batch folder can be uploaded to Google Drive for reporting.

🧠 Typical Workflow
Step	Script	Purpose
1️⃣	pdf-crawler.py	Crawl & download all available PDFs
2️⃣	clean_state.py	Remove duplicates, fix state data
3️⃣	batch_new_files.py	Organize new files for upload
4️⃣	Upload batch folders	Send to company Drive or archive system

⚡ Tips & Maintenance
1. Avoid editing .json files manually unless you know the structure.
2. Run clean_state.py regularly to keep the crawler lightweight.
3. If you want to start fresh, delete these:

``` yaml
Copy code
crawler_state.json
crawler_state_backup.json
upload_history.json
Upload_Batches/ 
```
Keep pdf_downloads/ safe — that’s your actual data.

🧰 Example Use Cases
1. Automatically collect OJK/BI regulations, press releases, or reports.
2. Build document datasets for AI/ML or text analysis.
3. Maintain public document archives for compliance tracking.

🧾 Requirements
All dependencies are listed in requirements.txt:

``` bash
Copy code
playwright
requests
beautifulsoup4
translatepy
tqdm
```

Install via:

```bash
pip install -r requirements.txt
```

👨‍💻 Author & Credits
Developed by Mohamad Lutfi
📍 PT AIRES Technology Indonesia
💬 Automation and Data Management Project (2025)

🛡️ License
MIT License © 2025
Free for personal or internal use with attribution to AIRES Technology.
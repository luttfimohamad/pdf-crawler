#!/usr/bin/env python3
import os
import sys
import time
import json
import hashlib
import re
from urllib.parse import urlparse, urljoin
import requests
from playwright.sync_api import sync_playwright, TimeoutError
from bs4 import BeautifulSoup
from translatepy import Translator

# ------------------- KONFIGURASI -------------------
HEADLESS = True
USER_AGENT = "GeneralPDFCrawler/1.0 (+youremail@example.com)"
OUT_DIR = "pdf_downloads"
MAX_PAGES = 500
DELAY = 1.0  # jeda antar halaman

STATE_FILE = "crawler_state.json"
LOG_FILE = "downloaded_pdfs_log.json"

translator = Translator()

# ------------------- UTILITAS -------------------
def sanitize_filename(s: str) -> str:
    s = s.strip()
    s = s.replace("_20", " ")
    return "".join(ch if (ch.isalnum() or ch in " ._-()[]") else "_" for ch in s)[:200]

def translate_filename_to_english(name: str) -> str:
    try:
        translated = translator.translate(name, "English")
        return translated.result
    except Exception as e:
        print(f"Translate failed ({e}), fallback to original name")
        return name

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {"visited": [], "queue": [], "downloaded": {}}

def save_state(st):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)

def load_log():
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {}

def save_log(log):
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)

def is_same_domain(url, root_domain):
    return urlparse(url).netloc == root_domain

def normalize_url(href, base):
    if not href:
        return None
    href = href.split("#")[0]
    return urljoin(base, href)

def looks_like_pdf(url):
    return url.lower().endswith(".pdf")

def get_filename_from_cd(cd_header):
    if not cd_header:
        return None
    matches = re.findall(r'filename\*?=([^;]+)', cd_header)
    if not matches:
        return None
    name = matches[0].strip().strip('"').strip("'")
    name = requests.utils.unquote(name)
    return name

def is_valid_pdf(path, min_size=1024):
    try:
        size = os.path.getsize(path)
        if size < min_size:
            return False
        with open(path, 'rb') as f:
            return f.read(4) == b"%PDF"
    except:
        return False

# ------------------- DOWNLOAD PDF -------------------
def download_pdf(url, outdir, session=None, max_retries=3):
    if session is None:
        session = requests.Session()
    last_exc = None

    for attempt in range(1, max_retries + 1):
        try:
            resp = session.get(url, headers={"User-Agent": USER_AGENT}, stream=True, timeout=30)
            resp.raise_for_status()

            cd = resp.headers.get("content-disposition")
            fname = None
            if cd:
                fname = get_filename_from_cd(cd)
            if not fname:
                raw = os.path.basename(urlparse(url).path)
                raw = requests.utils.unquote(raw)
                name_no_ext, ext = os.path.splitext(raw or "download.pdf")
                translated = translate_filename_to_english(name_no_ext)
                fname = sanitize_filename(translated) + ext
            else:
                name_no_ext, ext = os.path.splitext(fname)
                translated = translate_filename_to_english(name_no_ext)
                fname = sanitize_filename(translated) + ext

            candidate = os.path.join(outdir, fname)
            if os.path.exists(candidate):
                if is_valid_pdf(candidate):
                    print(f"Skip valid existing file: {fname}")
                    return candidate
                else:
                    print(f"Invalid/corrupt file found, re-downloading: {fname}")
                    try:
                        os.remove(candidate)
                    except:
                        pass

            tmp_path = candidate + ".part"
            with open(tmp_path, "wb") as f:
                for chunk in resp.iter_content(1024 * 64):
                    if chunk:
                        f.write(chunk)

            if not is_valid_pdf(tmp_path):
                print(f"Invalid PDF after download: {tmp_path}")
                try:
                    os.remove(tmp_path)
                except:
                    pass
                raise RuntimeError("Invalid PDF")

            os.replace(tmp_path, candidate)
            return candidate

        except Exception as e:
            last_exc = e
            print(f"[Retry {attempt}/{max_retries}] Download error: {url} → {e}")
            time.sleep(1 * attempt)

    print(f"Failed to download after retries: {url}")
    raise last_exc

# ------------------- CRAWLER -------------------
def crawl(start_url):
    parsed = urlparse(start_url)
    root_domain = parsed.netloc
    os.makedirs(OUT_DIR, exist_ok=True)

    st = load_state()
    log = load_log()

    if not st["queue"]:
        st["queue"] = [start_url]
    st["visited"] = set(st.get("visited", []))
    st["downloaded"] = st.get("downloaded", {})

    session = requests.Session()
    pages_crawled = 0

    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=HEADLESS)
    context = browser.new_context(user_agent=USER_AGENT)
    page = context.new_page()

    try:
        while st["queue"] and pages_crawled < MAX_PAGES:
            url = st["queue"].pop(0)
            if url in st["visited"]:
                continue
            st["visited"].add(url)
            pages_crawled += 1
            print(f"[Crawl] {pages_crawled}. {url}")

            try:
                page.goto(url, wait_until="domcontentloaded", timeout=20000)
                try:
                    page.wait_for_load_state("networkidle", timeout=10000)
                except Exception:
                    pass
                time.sleep(0.3)
                html = page.content()
            except KeyboardInterrupt:
                print("Interrupted during navigation. Saving state & exiting.")
                save_state({"visited": list(st["visited"]), "queue": st["queue"], "downloaded": st["downloaded"]})
                save_log(log)
                sys.exit(0)
            except Exception as e:
                print("Warning: page.content/navigation issue:", e)
                try:
                    resp = session.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
                    resp.raise_for_status()
                    html = resp.text
                except Exception as e2:
                    print("Fallback failed:", e2)
                    continue

            soup = BeautifulSoup(html, "html.parser")
            for a in soup.find_all("a", href=True):
                href = normalize_url(a["href"], url)
                if not href:
                    continue

                if looks_like_pdf(href):
                    if href in st["downloaded"]:
                        continue
                    existing = log.get(href, {}).get("file")
                    if existing and os.path.exists(existing) and is_valid_pdf(existing):
                        st["downloaded"][href] = existing
                        continue

                    try:
                        print(" -> Download PDF:", href)
                        out_path = download_pdf(href, OUT_DIR, session=session)
                        st["downloaded"][href] = out_path
                        log[href] = {"file": out_path, "from": url}
                    except Exception as e:
                        print("Download failed:", href, e)
                    continue

                if is_same_domain(href, root_domain):
                    if href not in st["visited"]:
                        st["queue"].append(href)

            save_state({"visited": list(st["visited"]), "queue": st["queue"], "downloaded": st["downloaded"]})
            save_log(log)
            time.sleep(DELAY)

    except KeyboardInterrupt:
        print("Interrupted (Ctrl+C). Saving state & exiting.")
        save_state({"visited": list(st["visited"]), "queue": st["queue"], "downloaded": st["downloaded"]})
        save_log(log)
        sys.exit(0)
    finally:
        try:
            browser.close()
        except Exception as e:
            print("Error closing browser:", e)
        try:
            pw.stop()
        except Exception as e:
            print("Error stopping Playwright:", e)

    total_pdf = len(st["downloaded"])
    print(f"Crawling selesai. Total PDF: {total_pdf}")

# ------------------- MAIN -------------------
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="PDF Crawler + Auto Translate Filename (English)")
    parser.add_argument("url", help="Start URL untuk crawl")
    parser.add_argument("--max", type=int, default=500, help="Maks jumlah halaman")
    parser.add_argument("--out", default="pdf_downloads", help="Direktori output")
    args = parser.parse_args()

    START_URL = args.url
    MAX_PAGES = args.max
    OUT_DIR = args.out

    crawl(START_URL)

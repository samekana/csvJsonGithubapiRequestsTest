import json
import os
import re
import time
import requests
from pathlib import Path
from bs4 import BeautifulSoup,FeatureNotFound
from fake_useragent import UserAgent
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

#目录
# https://ncode.syosetu.com/n5162kr/
# https://ncode.syosetu.com/n5162kr/?p=2
#页码paging
# https://ncode.syosetu.com/n5162kr/1/
# https://ncode.syosetu.com/n5162kr/2/
# https://ncode.syosetu.com/n5162kr/109/

BASE_URL = "https://ncode.syosetu.com/n5162kr/"# 作品主页
NCODE = "n5162kr"  # 作品ID，作为分层目录名
# 落地目录：books/{ncode}/html & txt
ROOT_DIR = Path("books") / NCODE
HTML_DIR = ROOT_DIR / "html"
TXT_DIR  = ROOT_DIR / "txt"
META     = ROOT_DIR / "meta.json"   # 保存断点、总章节数等元数据

HTML_DIR.mkdir(parents=True, exist_ok=True)
TXT_DIR.mkdir(parents=True, exist_ok=True)

def get_soup(html: str) -> BeautifulSoup:
    """优先 lxml，其次 html5lib，最后内置 html.parser"""
    for parser in ("lxml", "html5lib", "html.parser"):
        try:
            return BeautifulSoup(html, parser)
        except FeatureNotFound:
            continue
    # 理论到不了这里
    raise RuntimeError("No HTML parser available, please install lxml or html5lib.")

def make_session():
    """带重试的 requests Session，温和限速"""
    s = requests.session()
    s.headers.update({"User-Agent": UserAgent().random})
    retry = Retry(
        total=3,backoff_factor=0.8,
        status_forcelist=(429,500, 502, 503, 504),
        allowed_methods=("GET",)
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))
    s.mount("http://", HTTPAdapter(max_retries=retry))
    return s

session = make_session()

def fetch_html(page:int)->str|None:
    """拉取章节 HTML；404 返回 None，其它异常抛出由上层处理"""
    url = f"{BASE_URL}{page}/"
    r = session.get(url,timeout=15)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.text

def parse_total_pages(html: str) -> int | None:
    """
    方案A：解析“1/109”这种总章节提示（快）
    方案B：找“次へ”（下一页）链接，不断试探（慢，作为兜底）
    """
    # A: 直接在 “p-novel__number” 中找 “当前/总数”
    # soup = BeautifulSoup(html, "lxml")
    soup = get_soup(html)
    num_node = soup.select_one("div.p-novel__number")
    if num_node and "/" in num_node.text:
        m = re.search(r"/\s*(\d+)", num_node.text)
        if m:
            return int(m.group(1))
    return None

def extract_plain_text(html: str) -> str:
    """
    提取正文纯文本：只取主要正文块（不含作者后记块）
    正文块选择器：div.js-novel-text.p-novel__text（你的样例正是如此）
    """
    soup = BeautifulSoup(html, "lxml")
    block = soup.select_one("div.js-novel-text.p-novel__text")
    if not block:
        return ""

    lines = []
    for p in block.find_all("p"):
        # 去掉 <br> 及多余空白
        txt = p.get_text(separator="", strip=True)
        if txt:
            lines.append(txt)
    return "\n".join(lines)

def save_file(page: int, html: str, text: str):
    html_path = HTML_DIR / f"{page:03d}.html"
    txt_path  = TXT_DIR  / f"{page:03d}.txt"
    html_path.write_text(html, encoding="utf-8")
    txt_path.write_text(text, encoding="utf-8")

def load_meta():
    if META.exists():
        return json.loads(META.read_text(encoding="utf-8"))
    return {"last_page": 0, "total_pages": None}

def save_meta(meta: dict):
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

def crawl_all(start_page: int = 1, polite_sleep: float = 1.0):
    meta = load_meta()
    last_page = max(meta.get("last_page", 0), start_page - 1)
    total_pages = meta.get("total_pages")

    # 先拉第一页拿总章数（更稳）
    if total_pages is None:
        first_html = fetch_html(1)
        if first_html is None:
            print("第1章不存在（或被删除），结束。")
            return
        total_pages = parse_total_pages(first_html)
        print("DEBUG:total_pages",total_pages)

        if total_pages is None:
            # 兜底：未知总数，改为“直到404为止”
            print("未检测到总章节数，将持续抓取直到遇到404。")
            # 同时保存第1章
            text = extract_plain_text(first_html)
            save_file(1, first_html, text)
            last_page = max(last_page, 1)
        else:
            # 有总数时保存第1章并更新元数据
            text = extract_plain_text(first_html)
            save_file(1, first_html, text)
            last_page = max(last_page, 1)
            meta["total_pages"] = total_pages
            save_meta(meta)
            print(f"检测到总章节数：{total_pages}。")

        time.sleep(polite_sleep)

    # 主循环
    page = last_page + 1
    while True:
        # 若知道总页数，超过就停
        if meta.get("total_pages") and page > meta["total_pages"]:
            print("已到最后一章，抓取完成。")
            break

        try:
            html = fetch_html(page)
            if html is None:
                # 404：没有这章。若未知总数，说明到头；若已知总数，提前终止
                if not meta.get("total_pages"):
                    print(f"第{page}章 404，判定为完结，停止。")
                else:
                    print(f"第{page}章 404（早于总数），停止（目录可能变动）。")
                break

            text = extract_plain_text(html)
            save_file(page, html, text)
            meta["last_page"] = page
            save_meta(meta)
            print(f"OK: 第{page}章 已保存。")

            page += 1
            time.sleep(polite_sleep)  # 温和限速，别太猛

        except requests.HTTPError as e:
            code = getattr(e.response, "status_code", None)
            # 5xx/429 之类临时错误：稍等重试；4xx（非404）通常是拒绝
            print(f"HTTP错误({code})，稍后重试本章：{page}")
            time.sleep(2.5)
            continue
        except requests.RequestException as e:
            print(f"网络异常：{e}，稍后重试本章：{page}")
            time.sleep(2.5)
            continue

if __name__ == "__main__":
    crawl_all(start_page=1, polite_sleep=1.2)

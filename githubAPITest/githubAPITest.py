"""
知识点总览：
- requests.Session 复用连接与默认请求头
- 401/403/5xx 的处理思路（raise_for_status、退避重试、速率限制）
- GitHub REST API：repos、languages、issues（注意 issues 会混入 PR）
- CSV 写入（Windows 友好：newline='' + utf-8-sig）
- 分页：解析响应头 Link 拿到 rel="next"
"""
import os, sys, time, argparse, csv, json
from pathlib import Path
import requests
from typing import Iterator, Dict, Any, Optional

API = "https://api.github.com"

class GitHubClient:
    """
    - 用 requests.Session 复用 HTTP 连接，统一设置请求头（Accept / User-Agent / Authorization）。
    - 封装 GET 请求，集中处理 5xx 重试与 403 速率限制（X-RateLimit-*）。
    - 暴露三个常用方法：get_repo / get_languages / iter_issues。
    """
    def __init__(self, token: Optional[str] = None, timeout=20):
        # Session：比每次 requests.get() 新建连接更省开销
        self.s = requests.Session()
        self.s.headers.update({
            # GitHub v3 推荐的 Accept
            "Accept": "application/vnd.github+json",
            # 任意非空 UA，便于平台识
            "User-Agent": "xct-learning-script",
            # 也可以按需加：
            "X-GitHub-Api-Version": "2022-11-28",
        })
        if token:
            # 注意：strip() 避免 token 末尾混入空格/换行导致 401 Bad credentials
            self.s.headers["Authorization"] = f"Bearer {token.strip()}"
        self.timeout = timeout

    def _get(self, url, **kwargs) -> requests.Response:
        # 简单重试 + 速率处理
        for i in range(4):# 最多尝试 4 次
            resp = self.s.get(url, timeout=self.timeout, **kwargs)
            # 速率限制：带 Token 时核心配额通常是 5000/h，未带 Token 只有 60/h
            if resp.status_code == 403 and "X-RateLimit-Remaining" in resp.headers:
                remain = resp.headers.get("X-RateLimit-Remaining", "0")
                if remain == "0":
                    reset = int(resp.headers.get("X-RateLimit-Reset", "0"))
                    sleep = max(0, reset - int(time.time()) + 1)
                    time.sleep(min(sleep, 60))  # 安全起见，最多等 60 秒再试
                    continue#重试
            # 5xx：服务端错误，常见于瞬时波动；做指数退避
            if resp.status_code >= 500:
                time.sleep(2 ** i)
                continue
            return resp# 正常返回（含 2xx / 4xx）；由上层决定是否 raise_for_status
        # 尝试多次仍不成功，交给调用方处理具体异常信息
        resp.raise_for_status()
        return resp

    def get_repo(self, owner, repo) -> Dict[str, Any]:
        r = self._get(f"{API}/repos/{owner}/{repo}")
        r.raise_for_status()
        return r.json()

    def get_languages(self, owner, repo) -> Dict[str, int]:
        r = self._get(f"{API}/repos/{owner}/{repo}/languages")
        r.raise_for_status()
        return r.json()

    def iter_issues(self, owner, repo, state="open", per_page=100, max_pages=1) -> Iterator[Dict[str, Any]]:
        url = f"{API}/repos/{owner}/{repo}/issues"
        params = {"state": state, "per_page": per_page}
        pages = 0
        while url and pages < max_pages:
            r = self._get(url, params=params)
            r.raise_for_status()
            items = r.json()
            for it in items:
                # 过滤 PR（issues API 会混入 PR）
                if "pull_request" not in it:
                    yield it
            url = _parse_next_link(r.headers.get("Link"))
            params = None  # 后续翻页使用 Link，不再传 params
            pages += 1

def _parse_next_link(link_header: Optional[str]) -> Optional[str]:
    # 解析 Link: <url>; rel="next", <url>; rel="last"
    """
    解析 GitHub 响应头 Link，提取 rel="next" 的 URL。
    Link 形如：
        <https://api.github.com/resource?page=2>; rel="next",
        <https://api.github.com/resource?page=5>; rel="last"
    我们只关心 rel="next"。
    """
    if not link_header:
        return None
    parts = [p.strip() for p in link_header.split(",")]
    for p in parts:
        if 'rel="next"' in p:
            start = p.find("<") + 1
            end = p.find(">")
            return p[start:end]
    return None

def save_json(path: Path, obj: Any):
    """把 Python 对象保存为 JSON 文件
    （UTF-8，无转义，缩进 2 空格）。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def save_issues_csv(path: Path, issues: list[dict]):
    """把 issues 列表写出为 CSV
    （Windows 友好：newline='' + utf-8-sig 便于 Excel 打开）。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["number", "title", "state", "created_at", "updated_at", "comments", "user_login", "labels"]
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for it in issues:
            w.writerow({
                "number": it.get("number"),
                "title": it.get("title", "").replace("\n", " ").strip(),
                "state": it.get("state"),
                "created_at": it.get("created_at"),
                "updated_at": it.get("updated_at"),
                "comments": it.get("comments"),
                "user_login": (it.get("user") or {}).get("login"),
                "labels": ",".join([lb.get("name","") for lb in it.get("labels", [])]),
            })

def save_languages_csv(path: Path, lang_map: dict[str, int]):
    """把语言统计写出为 CSV（两列：language, bytes）。
    你可以在下游再读取此 CSV，计算百分比并画图。
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["language", "bytes"])
        for k, v in lang_map.items():
            w.writerow([k, v])

def main():
    ap = argparse.ArgumentParser(description="Export GitHub repo info (JSON + CSV).")
    ap.add_argument("owner", help="仓库拥有者，例如 samekana")
    ap.add_argument("repo", help="仓库名，例如 BMIPythonCode")
    ap.add_argument("--max-pages", type=int, default=2, help="issues 抓取最大页数")
    ap.add_argument("--out", default="out", help="输出目录")
    args = ap.parse_args()

    # 从环境变量读取 Token（建议在 PyCharm 的运行配置里显式设置，避免会话继承问题）
    # token = os.getenv("GITHUB_TOKEN")
    gh = GitHubClient(token=os.getenv("GITHUB_TOKEN"))

    # 三个端点：repo 概览 / 语言统计 / issues（分页）
    repo = gh.get_repo(args.owner, args.repo)
    langs = gh.get_languages(args.owner, args.repo)
    issues = list(gh.iter_issues(args.owner, args.repo, state="open", per_page=100, max_pages=args.max_pages))

    # 输出到目标目录：既保存原始 JSON 便于排错，也导出 CSV 便于分析
    out_dir = Path(args.out) / f"{args.owner}_{args.repo}"
    save_json(out_dir / "repo.json", repo)
    save_json(out_dir / "issues.json", issues)
    save_json(out_dir / "languages.json", langs)
    save_issues_csv(out_dir / "issues.csv", issues)
    save_languages_csv(out_dir / "languages.csv", langs)

    print(f"Done. JSON/CSV 已输出到: {out_dir.resolve()}")

if __name__ == "__main__":
    try:
        main()
    except requests.HTTPError as e:
        print("HTTPError:", e, file=sys.stderr)
        if e.response is not None:
            print("Status:", e.response.status_code, file=sys.stderr)
            print("Body:", e.response.text[:500], file=sys.stderr)
        sys.exit(1)
    except requests.RequestException as e:
        print("网络请求异常:", e, file=sys.stderr)
        sys.exit(2)
        """
        需要命令行执行
        python githubAPITest.py samekana BMIPythonCode --out ./data --max-pages 3
        """

import os
import requests

API = "https://api.github.com"
"""
Windows PowerShell：$env:GITHUB_TOKEN="你的token"
Windows CMD：set GITHUB_TOKEN=你的token（仅当前窗口）
Linux/macOS：export GITHUB_TOKEN=你的token
"""
# TOKEN = ""
TOKEN = os.getenv("GITHUB_TOKEN")
print("Python 里读到的 TOKEN 长度：", 0 if TOKEN is None else len(TOKEN))
#获取仓库信息
def get_repo(owner:str, repo:str) -> dict:
    r = requests.get(f"{API}/repos/{owner}/{repo}",
                     timeout=15,
                     headers={"Accept": "application/vnd.github+json",
                              "USer-Agent": "xct-learning",
                              "Authorization": f"Bearer {TOKEN}",
                              "X-GitHub-Api-Version": "2022-11-28",})
    try:
        r.raise_for_status()
    except requests.HTTPError as e:
        # 打印更可读的错误上下文，便于排查
        print(f"HTTPError: {e} | url={API}/repos/{owner}/{repo}")
        try:
            print("Response JSON:", r.json())
        except Exception:
            print("Response Text:", r.text[:300])
        raise
    return r.json()

#获取语言占比
def get_language(owner:str, repo:str):
    r = requests.get(f"{API}/repos/{owner}/{repo}/languages",
                     timeout=15,
                     headers={"Accept": "application/vnd.github+json",
                              "Authorization": f"Bearer {TOKEN}",
                              "USer-Agent": "xct-learning"})
    try:
        r.raise_for_status()
    except requests.HTTPError as e:
        print(f"HTTPError: {e} | url={API}/repos/{owner}/{repo}/languages")
    return r.json()

#获取issues（项目的「问题跟踪/任务管理」功能）
def list_open_issues(owner:str, repo:str,per_page:int=30):
    """
    state=open → 只获取还没关闭的 issue
    per_page → 一页最多多少条（默认 30）
    headers：
    Accept → 指定返回 JSON 格式
    User-Agent → 必须告诉 GitHub 你是谁（随便写个字符串）
    """
    r=requests.get(f"{API}/repos/{owner}/{repo}/issues",
                   params={"per_page": per_page,
                           "state": "open"},
                   timeout=15,
                   headers={"Accept": "application/vnd.github+json",
                            "Authorization": f"Bearer {TOKEN}",
                            "USer-Agent": "xct-learning"})
    try:
        r.raise_for_status()
    except requests.HTTPError as e:
        print(f"HTTPError: {e} | url={API}/repos/{owner}/{repo}/issues")
    items=r.json()
    """
    把返回结果转成 Python 对象（list of dict）。
    过滤掉带 "pull_request" 字段的项，因为 GitHub API 会把 PR 也混在 issues 里。
    """
    return [it for it in items if "pull_request" not in it]

if __name__ == "__main__":
    """
    参数是仓库的拥有者 owner 
    仓库名 repo
    """
    owner="samekana"
    # repo="BMIPythonCode"
    repo="bs_lms"
    info=get_repo(owner,repo)
    print(info)
    print("full_name",info["full_name"])
    print("stars:",info["stargazers_count"])
    print("open_issues:",info["open_issues_count"])
    print("default_branch:",info["default_branch"])

    lang_map=get_language(owner, repo)
    print(lang_map)# 形如{'Python': 360360, 'Makefile': 2527}
    total = sum(lang_map.values()) or 1
    ranked = sorted([(k, v, round(v / total * 100, 2)) for k, v in lang_map.items()],
                    key=lambda x: x[1], reverse=True)
    for name, bytes_, pct in ranked:
        print(f"{name:10s} {bytes_:>10d}  {pct:>6.2f}%")
    # Python 360360 99.30 %
    # Makefile 2527 0.70 %

    issues = list_open_issues(owner,repo,per_page=50)
    print("open issues (not PR)",len(issues))
    #打印前 5 个 issue，格式：
    for issue in issues[:5]:
        #issue编号 标题（最多60字符）
        print(f"#{issue['number']}{issue['title'][:60]}")




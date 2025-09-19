import requests
import cloudscraper
from fake_useragent import UserAgent
# #自己创建随机调用UA
# import random
# UAlist=[
#     "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
#     "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1",
#     "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Safari/605.1.15",
#     "Mozilla/5.0 (Linux; Android 8.0.0; SM-G955U Build/R16NW) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36"
# ]
# #随机调用
# print(random.choice(UAlist))
# print(UserAgent().random)

def sessionMethod():
    # 先访问文章页面，获取 cookie
    session = requests.Session()
    article_url = "https://www.reliant.co.uk/blog/what-is-the-difference-between-uhd-and-4k/"
    session.get(article_url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/122.0.0.0 Safari/537.36",
    })
    # 再用 session 请求图片
    img_url = "https://www.reliant.co.uk/blog/wp-content/uploads/2023/10/4kuhd1.jpg"
    r = session.get(img_url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/122.0.0.0 Safari/537.36",
        "Referer": article_url,
    })

    r.raise_for_status()

    with open("picture4k.jpg", "wb") as f:
        f.write(r.content)

    print("已保存!!")

def cloudscraperMethod():
    scraper = cloudscraper.create_scraper(browser="chrome")
    url = "https://www.reliant.co.uk/blog/wp-content/uploads/2023/10/4kuhd1.jpg"
    r = scraper.get(url)
    r.raise_for_status()
    with open("picture4k.jpg", "wb") as f:
        f.write(r.content)

if __name__ == '__main__':
    cloudscraperMethod()

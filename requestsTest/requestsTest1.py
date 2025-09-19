#pip install requests
import requests
if __name__ == "__main__":
    #目标url
    url = "https://www.youtube.com/"
    #构建请求头(字典形式kv)
    headers = {
        "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
    }
    #发送请求
    # r = requests.get(url)
    r = requests.get(url, headers=headers)
    #打印请求内容
    print(r.status_code)#200
    """
    text:str（文本文件）
    content:bytes，可以decode解码（图片，音频，视频）
    """
    # print(r.text)#响应内容会有乱码，requests模块会自动寻求一种解码方式
    # 默认utf-8
    # print(r.content.decode())
    print(len(r.content.decode()))#无请求头656584，UA662293
    # print(r.url)
    # print(r.encoding)
    # print(r.request.headers)
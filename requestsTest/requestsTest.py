import requests

r = requests.get("https://httpbin.org/get",params={"string":"hello world"},timeout=5)
r.raise_for_status()            # 非 2xx 会抛异常
data = r.json()                 # 响应体转成 Python 字典
print("args:", data["args"])    # => args: {'string': 'hello world'}
print("orgin",data.get("origin"))# => 你的出口ip

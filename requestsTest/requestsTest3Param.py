# #解码module
from urllib.parse import quote, unquote
import requests
from fake_useragent import UserAgent
#url传参
#通过params携带参数字典
def getSelectResults(value):
# https://m.youtube.com/results?search_query=java
    url = " https://www.youtube.com/results?"
    headers = {
        "User-Agent": UserAgent().random,
    }
    kv = {"search_query":value}
    r=requests.get(url, params=kv,headers=headers)
    print(r.content.decode())

def urlUnquote(url):
    return unquote(url)
#quote() #明文转密文
#unquote()#密文转明文
# print(quote("参数"))
# print(unquote("https://rr8---sn-ouuqvjvhv-ioqee.googlevideo.com/videoplayback?expire=1758204172&ei=q7zLaJTeMNWZpt8Pptja6AY&ip=240a%3A61%3A3181%3A29a6%3Ac157%3A8726%3A5b4c%3Ae725&id=o-AFi5GV9ytUWpmHRKJxw9qYNVNJdAd6pvncLX0Pdog25I&itag=18&source=youtube&requiressl=yes&xpc=EgVo2aDSNQ%3D%3D&met=1758182571%2C&mh=wR&mm=31%2C29&mn=sn-ouuqvjvhv-ioqee%2Csn-oguelnzl&ms=au%2Crdu&mv=m&mvi=8&pl=37&rms=au%2Cau&initcwndbps=781250&bui=ATw7iSVnHZzLtsXZwJwR7IupW8wbepy6v1IUzbXdczbWE7qqHznsHMwhJkDFBJ0lBiC5bGEkLWEYv_5R&spc=hcYD5Rk3GajQjx5J_ab_4aMHZG5insaiYA7BoF5DVy_4nfGCfwm7ulbdmwPBwzxr_oU94G8&vprv=1&svpuc=1&mime=video%2Fmp4&ns=DoCu8O-12R7gX56vtukoO5oQ&rqh=1&gir=yes&clen=13172191&ratebypass=yes&dur=182.648&lmt=1757616628844257&mt=1758182045&fvip=4&fexp=51355912%2C51552689%2C51565116%2C51565681%2C51580968&c=WEB&sefc=1&txp=4538534&n=-iOfqQFNeqJ2JQ&sparams=expire%2Cei%2Cip%2Cid%2Citag%2Csource%2Crequiressl%2Cxpc%2Cbui%2Cspc%2Cvprv%2Csvpuc%2Cmime%2Cns%2Crqh%2Cgir%2Cclen%2Cratebypass%2Cdur%2Clmt&lsparams=met%2Cmh%2Cmm%2Cmn%2Cms%2Cmv%2Cmvi%2Cpl%2Crms%2Cinitcwndbps&lsig=APaTxxMwRAIgDdNcWmq_UavxYyyy6NRWxN-udqreh0NctJagsE2NeHICIA3yKXgKvLuBMU22V-lyAEkIO_hL2_Xpqti6oXBnUK6E&sig=AJfQdSswRAIgN40uC06pWYo1Bc1FH5uboh0g8sNr5KT7GRXFaUFyN-UCIADbeuJ5ezQGaKCu5-0mltSbsY8CUueET9zSzqjBg2o_&cpn=G9ydKYYmGX-N41Nf&cver=2.20250915.00.00&ptk=youtube_single&oid=8rOPjv_ej2bAgpr5WXH9gg&ptchn=GmO0S4S-AunjRdmxA6TQYg&pltype=content"))

if __name__ == "__main__":
    value = input("write u search keyword: ")
    getSelectResults(value)

    # str = urlUnquote("https://rr5---sn-oguesndr.googlevideo.com/videoplayback?expire=1758217408&ei=X_DLaPPINoanvcAPw-jXsAQ&ip=240a%3A61%3A3181%3A29a6%3Ac157%3A8726%3A5b4c%3Ae725&id=o-ANNyMmDEvF5Y-4JY8Rv3FCST3viWh459puj52eBna0YY&source=youtube&requiressl=yes&xpc=EgVo2aDSNQ%3D%3D&met=1758195807%2C&mh=Qr&mm=31%2C29&mn=sn-oguesndr%2Csn-ogueln67&ms=au%2Crdu&mv=m&mvi=5&pl=37&rms=au%2Cau&initcwndbps=782500&spc=hcYD5fxKrO6vgeFu0GieUPvDjMqXUZrb2TqMg7BxrfBGhUYo0xsL&svpuc=1&ns=b5s7nqzqUzAQpiqyFEOElDAQ&sabr=1&rqh=1&mt=1758195252&fvip=2&keepalive=yes&fexp=51331020%2C51552689%2C51565116%2C51565681%2C51580968&c=MWEB&n=JrjN5eJDDMRI5Q&sparams=expire%2Cei%2Cip%2Cid%2Csource%2Crequiressl%2Cxpc%2Cspc%2Csvpuc%2Cns%2Csabr%2Crqh&sig=AJfQdSswRQIgLUH7zhvrAFz-z5pyEuuCn9e9BxxuIxbnPPsasuHWWwsCIQDry-n-gR5ikgBn9hdhFbs6XuvgVR_Joqipx0TQPAMdXg%3D%3D&lsparams=met%2Cmh%2Cmm%2Cmn%2Cms%2Cmv%2Cmvi%2Cpl%2Crms%2Cinitcwndbps&lsig=APaTxxMwRAIgOIKlcw9AV_jDboXUgwZSbhdXI8rUItUY7p-iM73aE2oCIErQDxvSWELVyB5X9x4Er4PSp3uANyXbFGN8A5SnsPBv&cpn=xITjajrtfWvLrmXz&cver=2.20250915.06.00&rn=15&alr=yes")
    # print(str)
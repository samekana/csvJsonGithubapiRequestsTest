import requests
from fake_useragent import UserAgent
def downloadMusic(url):
    headers = {
        "UserAgent": UserAgent().random,
    }
    r = requests.get(url,headers=headers)
    with open("music.mp3","wb") as f:
        f.write(r.content)
if __name__ == "__main__":
    # downloadMusic("https://m701.music.126.net/20250918210249/ce8abae05def230b322f2d0b6453a9d5/jdyyaac/obj/w5rDlsOJwrLDjj7CmsOj/62518383436/a8ed/07fe/6d68/eddfb8ae3b75d9e282e9f33ac9cba347.m4a?vuutv=2hr8DLPWsjLNYqbsWKOzOpc4A2G2wXaPDfAdOUe2561fCcQo0/IQc6uBOVyVTKo6BdJjf1+SAQdLdIJUASX8LaZxj7Ki3XopyW0FynxnSvZg9DJnlPKrb8vpFpfcJFhihey46yiBIUq18WaSS199VpLau3MOzQRmZmoj7K5UPmyzaQLntGhcQEHqCYWcD8lf10fu0nqSIpRaK6H+uJYoP3n2QdPi7daf2ywCK8UN+ZNdVz54yD9UUzkPKlWC/SnWBrjHyhI70XZkUSfScZqRCU43pU/KtBazep3a7fy6vGFo/+vDKhsL1nrS2PtaMsvTixL+LMZbw2+65fdInbR7kZdN/gIUxky/AoZeH8sTZkA=&cdntag=bWFyaz1vc193ZWIscXVhbGl0eV9zdGFuZGFyZA")
    downloadMusic("https://m.youtube.com/watch?v=pjxYK4RZ7zc")
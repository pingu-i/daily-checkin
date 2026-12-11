import requests, re

def sign(cookie):
    if not cookie: return {"success": False, "message": "未配置 Cookie"}
    base = "https://xn--pxtr7m.net"
    headers = {"Cookie": cookie, "User-Agent": "Mozilla/5.0"}
    def strip_tags(s): return re.sub(r'<[^>]+>', ' ', s).replace('&nbsp;', ' ').strip()
    def parse_state(html):
        t = strip_tags(html)
        total_m = re.search(r'总签到：(\d+)', t)
        cont_m = re.search(r'连续签到：(\d+)', t)
        total = int(total_m.group(1)) if total_m else None
        cont = int(cont_m.group(1)) if cont_m else None
        latest = None
        li = t.find("最新签到：")
        if li >= 0: latest = t[li+5:li+29].split("连续")[0].strip()
        return total, cont, latest
    try:
        home = requests.get(base + "/", headers=headers, allow_redirects=False, timeout=15)
        m = re.search(r'/users/(\d+)/usercenter', home.text)
        if not m: return {"success": False, "message": "Cookie 失效或未登录"}
        uid = m.group(1)
        uc_url = f"{base}/users/{uid}/usercenter"
        before_total, _, _ = parse_state(requests.get(uc_url, headers=headers, timeout=15).text)
        requests.get(base + "/qiandao", headers=headers, timeout=15)
        after_total, after_cont, after_latest = parse_state(requests.get(uc_url, headers=headers, timeout=15).text)
        if before_total and after_total and after_total > before_total:
            return {"success": True, "message": f"签到成功，连续{after_cont}天"}
        elif after_latest and re.search(r'秒|分|刚|just', after_latest):
            return {"success": True, "message": f"今日已签，连续{after_cont}天"}
        return {"success": False, "message": f"状态未变，连续{after_cont}天"}
    except Exception as e: return {"success": False, "message": f"异常: {str(e)}"}

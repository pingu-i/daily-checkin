import requests, re
def sign(cookie):
    if not cookie: return {"success": False, "message": "未配置 Cookie"}
    url = "https://bbs.talkop.net/k_misign-sign.html"
    headers = {"Cookie": cookie, "User-Agent": "Mozilla/5.0"}
    try:
        res_p = requests.get(url, headers=headers, timeout=15)
        if "您的签到排名" in res_p.text or "今日已签" in res_p.text:
            return {"success": True, "message": "今日已签"}
        h = re.search(r'formhash=(.*?)&', res_p.text) or re.search(r'name="formhash" value="(.*?)"', res_p.text)
        if h:
            api = f"https://bbs.talkop.net/plugin.php?id=k_misign:sign&operation=qiandao&formhash={h.group(1)}&format=empty"
            requests.get(api, headers=headers, timeout=15)
            return {"success": True, "message": "签到完成"}
        return {"success": False, "message": "令牌获取失败"}
    except Exception as e: return {"success": False, "message": f"网络异常: {str(e)}"}

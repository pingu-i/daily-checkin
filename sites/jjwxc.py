import requests
def sign(cookie):
    if not cookie: return {"success": False, "message": "未配置 Cookie"}
    url = "https://my.jjwxc.net/backend/signin.php?action=signin"
    headers = {"Cookie": cookie, "User-Agent": "Mozilla/5.0", "Referer": "https://my.jjwxc.net/backend/signin.php", "X-Forwarded-For": "116.228.89.1"}
    try:
        res = requests.get(url, headers=headers, timeout=20)
        if "signinfo" in res.text or "200" in res.text or "已签到" in res.text:
            return {"success": True, "message": "签到成功/今日已签"}
        return {"success": False, "message": "异地拦截，请更新Cookie"}
    except Exception as e: return {"success": False, "message": f"网络错误: {str(e)}"}

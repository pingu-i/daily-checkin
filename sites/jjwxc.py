import requests
import re

def sign(cookie):
    if not cookie:
        return {"success": False, "message": "未配置 Cookie"}

    # 【防弹衣】强制剔除所有非英文字符（包括那个该死的省略号、空格、换行）
    # 只要不是标准的英文字母、数字和标点，全部干掉
    safe_cookie = re.sub(r'[^\x20-\x7E]+', '', cookie)

    url = "https://my.jjwxc.net/backend/signin.php?action=signin"
    headers = {
        "Cookie": safe_cookie,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://my.jjwxc.net/backend/signin.php",
        "X-Forwarded-For": "116.228.89.1" # 模拟国内IP
    }
    try:
        res = requests.get(url, headers=headers, timeout=20)
        # 完全沿用你旧代码的成功判断逻辑
        if "signinfo" in res.text or "200" in res.text or "已签到" in res.text:
            return {"success": True, "message": "签到成功/今日已签"}
        return {"success": False, "message": "异地拦截或未登录 (请刷新Cookie后再运行)"}
    except Exception as e: 
        return {"success": False, "message": f"网络错误: {str(e)}"}

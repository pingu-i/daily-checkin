import requests
import re


def sign(cookie):
    if not cookie:
        return {"success": False, "message": "未配置 Cookie"}

    # 只保留标准 ASCII 字符，过滤中文省略号、换行等非法字符
    safe_cookie = re.sub(r'[^\x20-\x7E]+', '', cookie)

    url = "https://my.jjwxc.net/backend/signin.php?action=signin"
    headers = {
        "Cookie": safe_cookie,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://my.jjwxc.net/backend/signin.php",
        "X-Forwarded-For": "116.228.89.1"
    }

    try:
        res = requests.get(url, headers=headers, timeout=20)
        text = res.text

        success_keywords = [
            "signinfo",
            "已签到",
            "已经签到",
            "今日已签",
            "今天已经签到",
            "重复签到",
            "不要重复"
        ]

        if any(k in text for k in success_keywords) or "200" in text:
            return {"success": True, "message": "签到成功/今日已签"}

        plain = re.sub(r'<[^>]+>', ' ', text)
        plain = re.sub(r'\s+', ' ', plain).strip()

        return {
            "success": False,
            "message": f"异地拦截或未登录 (HTTP {res.status_code}) {plain[:80]}"
        }

    except Exception as e:
        return {"success": False, "message": f"网络错误: {str(e)}"}

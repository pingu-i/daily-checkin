import requests
import re


def sign(cookie):
    if not cookie:
        return {"success": False, "message": "未配置 Cookie"}

    safe_cookie = cookie.replace('\n', '').replace('\r', '').strip()
    base = "https://xn--pxtr7m.net"

    headers = {
        "Cookie": safe_cookie,
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    }

    def strip_tags(s):
        return re.sub(r'<[^>]+>', ' ', s).replace('&nbsp;', ' ').strip()

    def parse_state(html):
        t = strip_tags(html)
        total_m = re.search(r'总签到：(\d+)', t)
        cont_m = re.search(r'连续签到：(\d+)', t)

        total = int(total_m.group(1)) if total_m else None
        cont = int(cont_m.group(1)) if cont_m else None

        latest = None
        li = t.find("最新签到：")
        if li >= 0:
            latest = t[li + 5:li + 29].split("连续")[0].split("补签")[0].strip()

        return total, cont, latest

    try:
        # 1. 访问首页找 UID
        home = requests.get(base + "/", headers=headers, allow_redirects=True, timeout=15)

        if "login" in home.url.lower():
            return {"success": False, "message": "Cookie 已过期（被重定向到登录页）"}

        m = re.search(r'/users/(\d+)/usercenter', home.text)
        if not m:
            return {"success": False, "message": "未找到用户ID（可能被防火墙拦截或Cookie失效）"}

        uid = m.group(1)
        uc_url = f"{base}/users/{uid}/usercenter"

        # 2. 签到前状态
        before_total, _, _ = parse_state(
            requests.get(uc_url, headers=headers, timeout=15).text
        )

        # 3. 触发签到
        q = requests.get(base + "/qiandao", headers=headers, timeout=15)

        # 4. 签到后状态
        after_html = requests.get(uc_url, headers=headers, timeout=15).text
        after_total, after_cont, after_latest = parse_state(after_html)
        after_text = strip_tags(after_html)

        # 情况1：总签到天数增加，说明本次新签到成功
        if (
            before_total is not None
            and after_total is not None
            and after_total > before_total
        ):
            return {
                "success": True,
                "message": f"签到成功，连续{after_cont}天，总计{after_total}天"
            }

        # 情况2：天数没变，说明今天可能已经签过了
        if (
            before_total is not None
            and after_total is not None
            and after_total == before_total
        ):
            if (
                q.status_code == 202
                or "已签到" in q.text
                or "已签到" in after_text
                or (
                    after_latest
                    and re.search(
                        r'秒|分|刚|今天|小时|just|second|minute|hour',
                        after_latest,
                        re.I
                    )
                )
            ):
                return {
                    "success": True,
                    "message": f"今日已签到，连续{after_cont}天，总计{after_total}天（最新：{after_latest}）"
                }

        return {
            "success": False,
            "message": f"状态未变（HTTP {q.status_code}），连续{after_cont}天，总计{after_total}天"
        }

    except Exception as e:
        return {"success": False, "message": f"异常: {str(e)}"}

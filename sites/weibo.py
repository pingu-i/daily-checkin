import requests
import time
import random
import re

def sign(cookie):
    if not cookie: 
        return {"success": False, "message": "未配置 Cookie"}
    
    # 支持多账号（用 @ 分隔）
    accounts = cookie.split("@")
    overall_success = False
    total_super = 0
    success_super = 0
    summary_msgs = []

    for idx, c in enumerate(accounts):
        c = c.strip()
        if not c: continue
        
        # 创建独立的 Session，保持 Cookie 一致性
        session = requests.Session()
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        })
        # 将字符串 Cookie 转为字典格式存入 Session
        for item in c.split(";"):
            if "=" in item:
                k, v = item.strip().split("=", 1)
                session.cookies.set(k, v)
        
        # 关键步骤：先访问一次微博，获取 XSRF-TOKEN 等动态凭证
        try:
            home_resp = session.get("https://weibo.com", timeout=15)
            uid = home_resp.headers.get("x-log-uid", "")
            if not uid:
                summary_msgs.append(f"账号{idx+1}: Cookie 无效或已过期")
                continue
            
            # 自动带上 XSRF-TOKEN 请求头，绕过校验
            xsrf_token = session.cookies.get("XSRF-TOKEN")
            if xsrf_token:
                session.headers.update({"x-xsrf-token": xsrf_token})
        except Exception:
            summary_msgs.append(f"账号{idx+1}: 网络连接微博失败")
            continue

        # --- 1. 获取超话列表（支持分页） ---
        super_list = []
        page = 1
        max_page = 1
        
        # 获取超话列表需要特定的 Referer
        list_headers = {
            "referer": f"https://weibo.com/u/page/follow/{uid}/231093_-_chaohua"
        }

        while page <= max_page:
            url = f"https://weibo.com/ajax/profile/topicContent?tabid=231093_-_chaohua&page={page}"
            try:
                resp = session.get(url, headers=list_headers, timeout=15).json()
                if resp.get("ok") != 1:
                    summary_msgs.append(f"账号{idx+1}: 获取超话列表失败")
                    break
                
                if page == 1:
                    max_page = resp.get("data", {}).get("max_page", 1)
                
                chaohua_items = resp.get("data", {}).get("list", [])
                for item in chaohua_items:
                    # 提取超话 ID (例如从 "100808..." 中提取)
                    oid = item.get("oid", "")
                    if ":" in oid:
                        cid = oid.split(":")[1]
                        title = item.get("title", "未知超话")
                        super_list.append({"id": cid, "title": title})
                
                page += 1
                time.sleep(1) # 翻页稍作停顿
            except Exception:
                summary_msgs.append(f"账号{idx+1}: 解析超话列表异常")
                break
                
        if not super_list:
            continue

        total_super += len(super_list)
        acc_success = 0
        acc_already = 0
        
        # --- 2. 循环签到 ---
        for item in super_list:
            cid = item["id"]
            title = item["title"]
            
            # 构建签到请求参数（完全仿照 PC 端格式）
            sign_url = "https://weibo.com/p/aj/general/button"
            params = {
                "ajwvr": "6",
                "api": "http://i.huati.weibo.com/aj/super/checkin",
                "texta": "签到",
                "textb": "已签到",
                "status": "0",
                "id": cid,
                "location": "page_100808_super_index",
                "timezone": "GMT+0800",
                "lang": "zh-cn",
                "plat": "Win32",
                "ua": session.headers["User-Agent"]
            }
            sign_headers = {
                "referer": f"https://weibo.com/p/{cid}/super_index"
            }

            try:
                # 发送签到请求
                resp = session.get(sign_url, params=params, headers=sign_headers, timeout=15)
                data = resp.json()
                code = str(data.get("code", ""))
                msg = data.get("msg", "")
                
                # 根据 PC 端接口的返回码判断结果
                if code == "100000":
                    acc_success += 1
                    success_super += 1
                elif code == "382004" or "已签到" in msg or "已经签到" in msg:
                    acc_already += 1
                    success_super += 1 # 已签到也算成功
                else:
                    # 其他情况视为失败，但不影响整体流程
                    pass
                
                # 必须的随机延时，防止请求过快被风控
                time.sleep(random.uniform(1.5, 3.5))
            except Exception:
                time.sleep(2) # 异常时稍微等待
                pass
        
        # 统计该账号的结果
        overall_success = (acc_success + acc_already > 0) or overall_success
        summary_msgs.append(f"账号{idx+1}: 成功{acc_success}个, 已签{acc_already}个 / 共{len(super_list)}个")
        
        # 多账号之间增加冷却时间
        time.sleep(5)

    if total_super == 0:
        return {"success": False, "message": f"未获取到任何超话数据 ({'; '.join(summary_msgs)})"}
        
    return {
        "success": overall_success, 
        "message": f"总计{total_super}个超话，成功签到{success_super}个 ({'; '.join(summary_msgs)})"
    }

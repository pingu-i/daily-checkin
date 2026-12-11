import requests, time, random
def sign(cookie):
    if not cookie: return {"success": False, "message": "未配置 Cookie"}
    accounts = cookie.split("@")
    overall_success, total_super, success_super = False, 0, 0
    summary_msgs = []
    for idx, c in enumerate(accounts):
        c = c.strip()
        if not c: continue
        headers = {"Cookie": c, "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)", "Referer": "https://m.weibo.cn/"}
        super_list, since_id = [], ""
        while True:
            url = f"https://m.weibo.cn/api/container/getIndex?containerid=100803_-_page_my_follow_super&page_type=super&since_id={since_id}"
            try:
                res = requests.get(url, headers=headers, timeout=15).json()
                if res.get("ok") != 1: break
                for card in res.get("data", {}).get("cards", []):
                    for group in card.get("card_group", []):
                        if group.get("card_type") == 165 and "containerid=" in group.get("scheme", ""):
                            super_list.append(group["scheme"].split("containerid=")[-1])
                since_id = res.get("data", {}).get("since_id", "")
                if not since_id: break
                time.sleep(1)
            except: break
        if not super_list: continue
        total_super += len(super_list)
        acc_success = 0
        for cid in super_list:
            checkin_url = f"https://weibo.com/p/aj/general/button?ajwvr=6&api=http://i.huati.weibo.com/aj/super/checkin&texta=&textb=&id={cid}&location=page_100808_super_index"
            try:
                resp = requests.get(checkin_url, headers=headers, timeout=15).json()
                if str(resp.get("code", "")) in ["100000", "382004"] or "已签到" in resp.get("msg", ""):
                    acc_success += 1
                    success_super += 1
                time.sleep(random.uniform(2, 5))
            except: pass
        overall_success = (acc_success > 0)
        summary_msgs.append(f"账号{idx+1}: {acc_success}/{len(super_list)}")
    if total_super == 0: return {"success": False, "message": "未获取到超话，Cookie失效"}
    return {"success": overall_success, "message": f"共{total_super}个，成功{success_super}个 ({'; '.join(summary_msgs)})"}

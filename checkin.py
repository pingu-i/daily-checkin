import os
import json
import datetime
import requests
from sites import ALL_SITES # 导入我们的插件清单

RESULTS_FILE = "data/results.json"
PUSH_KEY = os.environ.get('PUSHDEER_KEY')

def send_push(msg):
    if PUSH_KEY:
        try: requests.get(f"https://api2.pushdeer.com/message/push?pushkey={PUSH_KEY}&text={msg}", timeout=10)
        except: pass

def main():
    print("🚀 开始执行签到任务...")
    formatted_sites = {}
    msg_lines = []
    
    # 遍历所有注册的网站
    for site in ALL_SITES:
        site_name, env_key, sign_func = site["name"], site["env_key"], site["func"]
        raw_cookie = os.environ.get(env_key, "")
        cookie = raw_cookie.strip().replace('\n', '').replace('\r', '')
        print(f"正在处理: {site_name} ...")
        
        try:
            # 执行该网站的签到函数
            res = sign_func(cookie)
            success, message = res.get("success", False), res.get("message", "")
        except Exception as e:
            success, message = False, f"异常: {str(e)}"
        
        # 打印到控制台，方便你在 Actions 日志看
        msg_lines.append(f"{'✅' if success else '❌'} {site_name}: {message}")
        
        # 组装用于前端展示的数据
        formatted_sites[env_key] = {
            "name": site_name, "success": success,
            "message": message,
            "checked_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    send_push("每日签到报告\n" + "\n".join(msg_lines))

    # 把数据写入 JSON 文件
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    data = {}
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            try: data = json.load(f)
            except: pass
                
    if today not in data: data[today] = {}
    data[today]["sites"] = formatted_sites
    data[today]["last_run"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("💾 签到结果已保存！")

if __name__ == "__main__":
    main()

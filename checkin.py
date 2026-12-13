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
    # === 增加防重复运行检查 ===
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
                if today in existing_data and "sites" in existing_data[today]:
                    sites = existing_data[today]["sites"]
                    if all(site.get("success") is True for site in sites.values()):
                        print(f"✅ 今天 ({today}) 的所有网站已经全部签到成功，跳过本次执行。")
                        return
        except json.JSONDecodeError as e:
            # 如果 JSON 文件格式损坏（比如之前下载时中断了），这里会打印出来
            print(f"⚠️ 读取 results.json 失败: {e}，文件可能损坏。将继续执行今天的签到。")
        except Exception as e:
            # 捕获其他未知异常
            print(f"⚠️ 读取 results.json 时发生未知错误: {e}。将继续执行今天的签到。")
    # ==========================

    print("🚀 开始执行签到任务...")
    
    print("🚀 开始执行签到任务...")
    formatted_sites = {}
    msg_lines = []
    
    # 遍历所有注册的网站
    for site in ALL_SITES:
        site_name, env_key, sign_func = site["name"], site["env_key"], site["func"]
        raw_cookie = os.environ.get(env_key, "")
        # 强制清洗 Cookie 里的换行和空格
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

import os
import json
import datetime
import requests
from sites import ALL_SITES  # 导入我们的插件清单

RESULTS_FILE = "data/results.json"
PUSH_KEY = os.environ.get('PUSHDEER_KEY')


def send_push(msg):
    if PUSH_KEY:
        try:
            requests.get(
                f"https://api2.pushdeer.com/message/push?pushkey={PUSH_KEY}&text={msg}",
                timeout=10
            )
        except Exception:
            pass


def main():
    today = datetime.datetime.now().strftime("%Y-%m-%d")

    # 读取历史数据
    data = {}
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"⚠️ 读取 results.json 失败: {e}，文件可能损坏。将继续执行今天的签到。")
        except Exception as e:
            print(f"⚠️ 读取 results.json 时发生未知错误: {e}。将继续执行今天的签到。")

    existing_today_sites = data.get(today, {}).get("sites", {})

    # 如果今天所有网站都已经成功，直接跳过
    if existing_today_sites and all(
        site.get("success") is True for site in existing_today_sites.values()
    ):
        print(f"✅ 今天 ({today}) 的所有网站已经全部签到成功，跳过本次执行。")
        return

    print("🚀 开始执行签到任务...")
    formatted_sites = {}
    msg_lines = []

    for site in ALL_SITES:
        site_name = site["name"]
        env_key = site["env_key"]
        sign_func = site["func"]

        # 今天该网站已经成功过，直接复用，不重复签到
        old = existing_today_sites.get(env_key)
        if old and old.get("success") is True:
            formatted_sites[env_key] = old
            msg_lines.append(f"✅ {site_name}: 今日已成功，跳过重复执行")
            print(f"⏭️ {site_name} 今日已成功，跳过重复执行")
            continue

        raw_cookie = os.environ.get(env_key, "")
        cookie = raw_cookie.strip().replace('\n', '').replace('\r', '')
        print(f"正在处理: {site_name} ...")

        try:
            res = sign_func(cookie)
            success = res.get("success", False)
            message = res.get("message", "")
        except Exception as e:
            success = False
            message = f"异常: {str(e)}"

        msg_lines.append(f"{'✅' if success else '❌'} {site_name}: {message}")

        formatted_sites[env_key] = {
            "name": site_name,
            "success": success,
            "message": message,
            "checked_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    send_push("每日签到报告\n" + "\n".join(msg_lines))

    if today not in data:
        data[today] = {}

    data[today]["sites"] = formatted_sites
    data[today]["last_run"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("💾 签到结果已保存！")


if __name__ == "__main__":
    main()

# ============================================================
# 第 5 课：Token、成本、超时、重试、错误处理
#
# 运行：.\.venv\Scripts\python.exe 第5课_Token与重试.py
# 记得先把 key 换成你自己的（然后 Ctrl+S 保存）
# ==========================================================

import requests
import time

API_KEY = "sk-你的key"
URL = "https://api.deepseek.com/chat/completions"

def ask_once(prompt):
    """ 发送一次请求"""
    resp = requests.post(
        #Bearer字体后面要有空格
        URL,
        headers={"Authorization": "Bearer " + API_KEY,"Content-Type":"application/json"},
        json={"model":"deepseek-flash","messages":[{"role":"user","content":prompt}]},
        timeout=30

    )
    return resp

def ask_with_retry(prompt,max_retries=3):
    """带重复请求：失败最多max_retrise次"""
    for attempt in range(1,max_retries+1):
        try:
            resp = ask_once(prompt)

            if resp.status_code==200:
                return resp.json()
            if resp.status_code==401:
                print("KEY无效")
                return None
            if resp.status_code==402:
                print("余额不足")
                return None
            print(f"第{attempt}次失败，状态{resp.status_code},1s后重试")


        except requests.exceptions.Timeout:
            print(f"第{attempt}次超时，1s后重试")
        except requests.exceptions.ConnectionError:
            print(f"第{attempt}次连接失败，1s后重试")
        time.sleep(1)
    print("3次重试结束，仍然失败")
    return None


print("=== 看这次用了多少 token ===")
data = ask_with_retry("用一句话解释什么是 token")

if data:
    usage = data["usage"]
    print("输入 token（prompt_tokens）    :", usage["prompt_tokens"])
    print("输出 token（completion_tokens）:", usage["completion_tokens"])
    print("总 token（total_tokens）       :", usage["total_tokens"])
    print()
    print("回答：", data["choices"][0]["message"]["content"])
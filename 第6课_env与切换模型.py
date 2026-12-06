# ============================================================
# 第 6 课：用 .env 管理 key + 切换模型
#
# 运行：.\.venv\Scripts\python.exe 第6课_env与切换模型.py
#
# 注意：代码里没有 key！key 在 .env 文件里
# ============================================================

import os
import requests
from dotenv import load_dotenv

load_dotenv()


PROVIDERS={
    "deepseek":{
        "url":"https://api.deepseek.com/chat/completions",
        "model":"deepseek-flash",
        "key_env":"DEEPSEEK_API_KEY",
    },
    "qwen":{
        "url": "https://ws-3jr43fqrnfb8kgmh.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-plus",
        "key_env": "QWEN_API_KEY",
    },
}




def ask(providers,prompt):
    cfg=PROVIDERS[providers]
    api_key=os.getenv(cfg["key_env"])

    if not api_key:
        return f"没配置{cfg['key_env']} (在.env 里加入sk...)"

    resp = requests.post(
        cfg["url"],
        headers={"Authorization":"Bearer "+api_key,"Content-Type":"application/json"},
        json={
            "model":cfg["model"],
            "messages":[{"role":"user","content":prompt}],
        },
        timeout=30,
    )
    result=resp.json()
    if "choices" in result:
        return result["choices"][0]["message"]["content"]
    return "出错了:" + str(result)


print("用deepseek回答==")
print(ask("deepseek","用一句话解释什么是环境变量"))
print()

print("千问")
print(ask("qwen","用一句话解释什么是环境变量"))
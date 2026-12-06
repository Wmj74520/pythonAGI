# 演示：格式错误 → 重试 → 成功
# 运行：.\.venv\Scripts\python.exe 演示_格式错误重试.py
import json
from 个人AI对话助手 import ask

log = []


def record(text):
    print(text)
    log.append(text)


record("=== 演示：格式错误 → 重试 → 成功 ===")

messages = [
    {"role": "system", "content": "你是一个话很多的助手，回答前一定要先寒暄两句，再把结果说出来。"},
    {"role": "user", "content": "把「2026-12-03 学了多轮对话，难度3」整理成 JSON，字段：date、topic、difficulty。"},
]

record("\n--- 第 1 次：不强制 JSON（容易多嘴）---")
data, err = ask("deepseek", messages)
text = data["choices"][0]["message"]["content"]
record("AI 返回：")
record(text)
try:
    json.loads(text)
    record("解析成功（这次 AI 没多嘴，属于运气好）")
except json.JSONDecodeError:
    record("解析失败：AI 返回的不是合法 JSON ← 这就是「格式错误」")

record("\n--- 第 2 次：加 json_mode 强制 JSON 后重试 ---")
data2, err2 = ask("deepseek", messages, json_mode=True)
text2 = data2["choices"][0]["message"]["content"]
record("AI 返回：")
record(text2)
parsed = json.loads(text2)
record("解析成功：" + json.dumps(parsed, ensure_ascii=False))

with open("格式错误重试记录.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))
record("\n记录已保存到 格式错误重试记录.txt")

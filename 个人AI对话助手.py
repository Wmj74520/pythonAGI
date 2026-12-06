# ============================================================
# 阶段二项目：个人 AI 对话助手 v1
#
# 功能：多轮对话 + 超时重试 + 保存记录 + 结构化输出 + 切换模型
# 运行：.\.venv\Scripts\python.exe 个人AI对话助手.py
# ============================================================

import os                       #读取环境变量 
import json                     #存/读JSON文件  
import time                     #time.sleep()暂停
import requests                 #发送网络请求
from dotenv import load_dotenv  #调用load_dotenv()读取.env文件里的环境变量

load_dotenv()                   #把.env文件读进来

HISTORY_FILE = "chat_history.json"#对话记录存在这里 
RESULT_FILE = "test_results.json"#10个测试问题存在这里

#PROVIDERS配置表 更换服务商模块，主程序ask()取这里。
PROVIDERS = {
    "deepseek": {
        "url": "https://api.deepseek.com/chat/completions",
        "model": "deepseek-flash",
        "key_env": "DEEPSEEK_API_KEY",
    },
    "qwen": {
        "url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
        "model": "qwen-plus",
        "key_env": "QWEN_API_KEY",
    },
}

#ask()函数：调用API，返回JSON或错误信息；支持超时重试和json_mode；项目的运行启动核心模块
def ask(provider, messages, max_retries=3, json_mode=False):
    #参数：服务商，消息列表，   最大重复次数， 是否要JSON模式
   
    cfg = PROVIDERS[provider]          #provider是服务商(项目只配置了deepseek和qwen两个服务商)，cfg是服务商配置表。
    api_key = os.getenv(cfg["key_env"])#os.getenv()读取环境变量，cfg["key_env"]是服务商的key环境变量名,取出对应的key值。

    if not api_key:                    #如果没配置API密钥
        return None, f"没配置 {cfg['key_env']}"

    body = {"model": cfg["model"], "messages": messages}  #body是请求体，包含模型和消息列表
    if json_mode:                                         #如果json_mode为True，说明需要返回结构化JSON
        body["response_format"] = {"type": "json_object"} #response_format指定返回格式为json_object

    for attempt in range(1, max_retries + 1):             #网络发送请求最多3次，失败就重试
        try:
            resp = requests.post(                         #发送POST请求
                cfg["url"],
                headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},#headers包含授权信息和内容类型
                json=body,
                timeout=30,
            )

            # 200=成功；401=key不对；402/余额不足=需要充值；resp.status_code是HTTP状态码
            if resp.status_code == 200:
                return resp.json(), None
            if resp.status_code in (401, 402):            
                return None, f"错误码 {resp.status_code}（重试无用，请检查 key 或余额）" 
            print(f"第 {attempt} 次失败，状态码 {resp.status_code}，1 秒后重试")
        except requests.exceptions.Timeout:                #requests.exceptions.Timeout是请求超时异常（30s）
            print(f"第 {attempt} 次超时，1 秒后重试")
        except requests.exceptions.ConnectionError:        #requests.exceptions.ConnectionError是连接错误异常（网络问题）
            print(f"第 {attempt} 次连接失败，1 秒后重试")
        time.sleep(1)

    return None, "多次重试仍然失败"


#存储与读取模块
#存储对话历史的函数(把messages整个聊天记录表写进JSON文件)
def save_history(messages, filename=HISTORY_FILE):
    with open(filename, "w", encoding="utf-8") as f:        #encoding="utf-8"是为了支持中文
        json.dump(messages, f, ensure_ascii=False, indent=2)#json.dump()把Python对象写入JSON文件，ensure_ascii=False是为了支持中文，indent=2是为了美化输出

#读取对话历史的函数(从JSON文件读出整个聊天记录表)
def load_history(filename=HISTORY_FILE):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


#多轮对话模块
def chat_loop(provider="deepseek"): #采用deepseek服务商

    """多轮对话主循环"""             #messages是一个列表，里面每个元素是一个字典，字典包含role和content两个键，分别表示角色和内容。
    messages = load_history()       #load_history()函数从HISTORY_FILE文件中读取历史对话记录，如果文件不存在，则返回空列表。
    if not messages:                #如果messages为空列表，则说明没有历史记录，初始化一个系统消息，告诉AI它是一个简洁、友好的助手。
        messages = [{"role": "system", "content": "你是一个简洁、友好的助手。"}]

    print(f"=== 对话助手（{provider}）===")
    print("输入 quit 退出，输入 /clear 清空历史")

    while True:
        user_input = input("你：").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            save_history(messages)
            print("已保存对话记录，再见！")
            break
        if user_input == "/clear":
            messages = [{"role": "system", "content": "你是一个简洁、友好的助手。"}]
            save_history(messages)
            print("已清空历史")
            continue

        messages.append({"role": "user", "content": user_input})
        data, err = ask(provider, messages) #data是返回的JSON数据，err是错误信息，如果有错误则为字符串，否则为None
        if err:
            print("出错了：", err)
            messages.pop()                  #messages.pop()失败就把刚加的问题撤掉
            continue

        answer = data["choices"][0]["message"]["content"]  #answer ai回答信息存储位置
        #choices是一个列表，里面每个元素是一个字典，字典包含message键，message键对应的值是一个字典，包含role和content两个键，分别表示角色和内容。
        #[0]表示取列表的第一个元素，["message"]表示取字典的message键对应的值，["content"]表示取字典的content键对应的值。
        print("AI：", answer)                                                                                
        messages.append({"role": "assistant", "content": answer}) #将AI的回答添加到对话记录中(assistant角色)，以便下一轮对话使用
        save_history(messages)#对话写进文件中


#结构化输出模块
def ask_json(provider, prompt, max_tries=2):
    """让 AI 返回结构化 JSON；格式错就重试"""
    messages = [
        {"role": "user", "content": prompt + "\n只输出 JSON，不要任何解释。"}
    ]
    for attempt in range(1, max_tries + 1):
        data, err = ask(provider, messages, json_mode=True)
        if err:
            return None, err

        text = data["choices"][0]["message"]["content"]
        try:
            return json.loads(text), None #json.loads()把JSON字符串解析成Python对象，如果解析失败会抛出json.JSONDecodeError异常
        except json.JSONDecodeError:
            print(f"第 {attempt} 次：AI 返回的不是合法 JSON，重试...")
    return None, "多次重试仍不是合法 JSON"

#测试案例数据模块
TEST_QUESTIONS = [
    "用一句话解释什么是变量",
    "用一句话解释什么是函数",
    "用一句话解释什么是列表",
    "用一句话解释什么是字典",
    "用一句话解释什么是类",
    "用一句话解释什么是 API",
    "用一句话解释什么是 JSON",
    "用一句话解释什么是异常处理",
    "用一句话解释什么是虚拟环境",
    "用一句话解释什么是 Git",
]

#测试数据案例运行模块
def run_ten_questions(provider="deepseek"):
    """跑 10 个测试问题，把结果存进文件"""
    results = []
    for i, q in enumerate(TEST_QUESTIONS, 1): #enumerate(TEST_QUESTIONS, 1)是一个内置函数，它会返回一个迭代器，迭代器的每个元素是一个元组，元组的第一个元素是索引（从1开始），第二个元素是TEST_QUESTIONS列表中的问题。
        print(f"[{i}/10] 问：{q}")
        data, err = ask(provider, [{"role": "user", "content": q}])
        if err:
            results.append({"question": q, "answer": "出错了：" + err})
            print("   出错了：", err)
        else:
            answer = data["choices"][0]["message"]["content"]
            results.append({"question": q, "answer": answer}) #成功，存入results结构：问题+答案
            print("   答：" + answer)

    with open(RESULT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2) #测试用例全部完成，存储到测试结果文件RESULT_FILE。
    print(f"\n10 个测试问题已跑完，结果存到 {RESULT_FILE}")


#结构化演示输出模块
def demo_json(provider="deepseek"):
    """演示：让 AI 返回结构化 JSON""" 
    #prompt是多个字符串用括号拼起来，包含了要让AI解析的学习记录，以及要求返回的JSON格式字段。把要求文字段交给ask_json()函数，让他变成结构化数据。
    prompt = (
        "把下面学习记录整理成 JSON，字段固定为：\n"
        "- date：日期（字符串）\n"
        "- topic：主题（字符串）\n"
        "- difficulty：难度（数字 1-5）\n"
        "学习记录：2026-12-03 学了多轮对话和结构化输出，难度 3。"
    )
    data, err = ask_json(provider, prompt)
    if err:
        print("出错了：", err)
    else:
        print("解析成功：", data)


def main():
    print("=== 个人 AI 对话助手 v1 ===")
    print("1) 多轮对话")
    print("2) 跑 10 个测试问题")
    print("3) 结构化输出演示")
    print("4) 退出")
    choice = input("请选择：").strip()

    if choice == "1": 
        chat_loop()           #多轮对话模块
    elif choice == "2":
        run_ten_questions()   #测试用例运行模块
    elif choice == "3":
        demo_json()           #结构化输出演示模块
    elif choice == "4":
        print("再见")         #退出程序
    else:
        print("没有这个选项")


if __name__ == "__main__":   
    main()
#只有直接运行这个文件才执行 main()；
# 如果被别的文件 import，不会自动跑菜单,main() 根据你的选择，调用 chat_loop / run_ten_questions / demo_json
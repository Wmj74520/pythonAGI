# Python AI 学习项目集

这是我学习 Python 和 AI 应用开发的练习仓库，包含两个小项目：

1. **学习记录管理器**（阶段一）——Python 基础 + JSON 存储 + pytest 测试
2. **个人 AI 对话助手 v1**（阶段二）——调大模型 API + 多轮对话 + 结构化输出

---

## 环境准备

需要 Python 3.10 或以上。在本文件夹里创建并激活虚拟环境：

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

安装依赖：

```
pip install -r requirements.txt
```

---

## 项目一：学习记录管理器

一个命令行小工具，用来记录每天的学习内容。数据保存在 `records.json` 里。

**功能**：添加 / 查看 / 删除 / 修改 / 搜索学习记录，日期格式校验。

**启动**：

```
python 学习记录管理器.py
```

---

## 项目二：个人 AI 对话助手 v1

一个调用大模型 API 的命令行对话助手。

**功能**：

- 多轮对话（会记住上下文）
- 超时自动重试
- 对话记录自动保存到 `chat_history.json`
- 结构化输出（让 AI 返回 JSON）
- 一键跑 10 个测试问题，结果存到 `test_results.json`

**配置**（重要）：

1. 复制 `.env.example` 为 `.env`
2. 把里面的 `DEEPSEEK_API_KEY` 换成你自己的 key
3. `.env` 已在 `.gitignore` 中，不会被提交

**启动**：

```
python 个人AI对话助手.py
```

按提示选择：`1` 多轮对话 / `2` 跑 10 个测试问题 / `3` 结构化输出演示 / `4` 退出。

---

## 文件说明

| 文件 | 作用 |
|---|---|
| `学习记录管理器.py` | 阶段一主程序 |
| `个人AI对话助手.py` | 阶段二主程序 |
| `test_学习记录管理器.py` | 阶段一的自动化测试 |
| `records.json` | 学习记录数据（自动生成） |
| `chat_history.json` | 对话记录（自动生成） |
| `test_results.json` | 10 个测试问题的结果（自动生成） |
| `格式错误重试记录.txt` | 结构化输出容错演示记录 |
| `requirements.txt` | 依赖清单 |
| `.env.example` | 环境变量模板（复制为 `.env` 使用） |
| `.gitignore` | 忽略 .venv / .env / 缓存等 |

---

## 运行测试

```
pytest
```

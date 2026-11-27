# AI Agent 学习实验室

一个 Python 命令行助教。用同一个 Harness 驱动固定离线示例或 OpenAI GPT。代码按组件放置，便于一次只改一个环节。

- [中文学习手册与实验记录模板](docs/learning-guide.md)
- [中文演示文稿](docs/agent-learning-lab.pptx)

## 启动

需要 Python 3.11+。在项目根目录运行：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py --demo --trace
```

Windows PowerShell 中使用 `.venv\Scripts\Activate.ps1` 激活。演示使用固定脚本发起调用，实际执行 Markdown 检索、MCP stdio 查询和 SQLite 写入。依赖安装完成后，演示可以离线运行。

## 使用 GPT

在本机终端设置 `OPENAI_API_KEY` 环境变量。默认使用 `gpt-4.1-mini`，可用 `OPENAI_MODEL` 切换到账号可用且支持工具调用的 Responses API 模型。

```bash
python main.py --trace "本项目的 RAG 怎么检索？请给出来源"
python main.py --trace --skill "给我一个理解 MCP 的动手练习"
python main.py --trace
```

交互模式输入 `/study 问题` 为本轮加载学习 Skill，输入 `/exit` 退出。用 `记住：先看代码` 授权保存这条偏好。GPT 模式会把近期对话、已保存偏好和本轮使用的工具结果发送给 OpenAI。

## 代码地图

| 入口 | 职责 |
| --- | --- |
| `main.py` | CLI，装配模型、内存、MCP 客户端和 Harness |
| `agent/` | Responses API、离线模型和基础提示词 |
| `harness/` | 组装上下文、注册工具、执行调用和回填、停止条件 |
| `rag/` | 本地笔记、按段落进行关键词检索和来源标注 |
| `skills/` | 学习工作流的 Markdown 指令和加载入口 |
| `mcp_tools/` | MCP 客户端和独立服务进程 |
| `memory/` | SQLite 偏好持久化 |
| `docs/` | 学习手册和 PowerPoint |

默认数据库为 `.agent-data/memory.sqlite3`。可用 `--db 路径` 给实验使用独立数据库。

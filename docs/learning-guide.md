# AI Agent 动手学习手册

先完整跑一遍，再沿调用链拆开实验。每次只改一处，记录改动前后的输出。

## 1. 跑通并读懂一次调用

按 [README](../README.md) 安装依赖，然后执行：

```bash
python main.py --demo --trace
```

你会看到 `mcp tools/list: course_progress`，随后是 `search_notes`、`course_progress`、`remember_preference`。第二题返回已完成 2 节、共 6 节、还剩 4 节。最后可看到写入 SQLite 的「先看代码」。trace 走标准错误，回答走标准输出。

```mermaid
sequenceDiagram
  participant C as CLI
  participant H as Harness
  participant G as GPT 或 Demo
  participant T as RAG、MCP 或 SQLite 工具
  C->>H: 问题与 Skill 开关
  H->>G: 指令、上下文和工具 schema
  G-->>H: function_call 和 call_id
  H->>T: 解析参数并执行
  T-->>H: JSON 结果
  H->>G: 携带相同 call_id 的 function_call_output
  G-->>H: 最终回答
  H-->>C: 打印文本并保留近期历史
```

## 2. 六个实验

### 01 · Agent 与提示词

- **读** [model.py](../agent/model.py) 中的 `respond()` 和 [prompt.md](../agent/prompt.md)。找出 `instructions`、`input`、`tools` 各从哪里来。
- **改** 给提示词加一句「回答最后一行写『下一步：』并附一个实验」。
- **验收** 配置 API Key 后，用 `python main.py --trace "介绍 Harness"` 对比修改前后。离线模式返回固定工具结果，用来复现流程。

### 02 · Harness 与上下文管理

- **读** [runtime.py](../harness/runtime.py) 的 `configure()`、`turn()`、`invoke()`。沿着同一个 `call_id` 找请求和结果。
- **改** 将 `HISTORY_TURNS` 从 3 改成 1。运行三题演示，再改回 3。
- **验收** `python main.py --demo --trace` 第三题显示 `history_turns=1`，恢复后显示 2。把 `MAX_TOOL_ROUNDS` 临时设为 0，可验证停止分支。这里以轮数截断，有兴趣可扩展成 token 预算。

### 03 · RAG

- **读** [search.py](../rag/search.py)。它按段落检索，按命中词数排序并返回三个带文件名的片段。
- **改** 新增 `rag/knowledge/evaluation.md`，写入独有术语 `EvalBeacon`。执行 `python main.py --demo --trace "EvalBeacon"`。
- **验收** 返回结果包含 `evaluation.md`。换一个不存在的词应得到空列表。再用 GPT 模式跑同一问题，检查最终回答是否保留来源。

### 04 · Skill

- **读** [SKILL.md](../skills/study/SKILL.md) 和 [loader.py](../skills/loader.py)。追踪 `--skill` 如何改变该轮的 `instructions`。
- **改** 在 Skill 中要求先给一条验收命令，再解释为什么。
- **验收** 用 GPT 对比 `python main.py --trace "给我一个 RAG 练习"` 和同一命令加 `--skill`。结合 trace 的 `skill=True` 和答案格式判断效果。交互中也可用 `/study 给我一个 RAG 练习`。

### 05 · MCP

- **读** [client.py](../mcp_tools/client.py) 如何启动独立进程并初始化会话，再看 [server.py](../mcp_tools/server.py) 的工具声明。
- **改** 将服务器的课程总数和工具说明改成 8。
- **验收** `python main.py --demo --trace "已完成 2 课，查进度"` 应得到还剩 6 节。MCP 的输入 schema 来自 `tools/list`，调用经 `tools/call` 走 stdio。Demo 的进度测试固定传 2，任意课数用 GPT 模式验证。
- **扩展** 在服务端用 `@server.tool()` 添加只读工具。重新启动后先看 trace 是否发现，再通过 GPT 提问验证调用，无需在 Harness 手写该工具的 schema。

### 06 · 持久记忆

- **读** [store.py](../memory/store.py) 和 `invoke()` 的写入条件。对话历史只存在进程内，偏好存入 SQLite。
- **改** 用自定义数据库写一条新偏好，然后在第二个 Python 进程读取：

```bash
python main.py --demo --db .agent-data/experiment.sqlite3 "记住：先做小实验"
python -c 'from pathlib import Path; from memory.store import Memory; print(Memory(Path(".agent-data/experiment.sqlite3")).recent())'
```

- **验收** 第二条命令能看到「先做小实验」。实际接入 GPT 后，可以用同一 `--db` 启动新会话，请它按保存的偏好给学习建议。

## 3. 继续迭代

第一次扩展可以选「新增一个 MCP 工具」「替换 RAG 排名」或「给历史设定 token 预算」。在后续对话中贴实验记录、trace 和你希望改变的行为，就可以从对应目录继续改。

| 日期 | 实验与改动 | 我的预期 | 实际结果或 trace | 下一步 |
| --- | --- | --- | --- | --- |
| 初始基线 | `python main.py --demo --trace` | 检索带来源、MCP 剩 4 课、偏好写入 | 用本机结果填写 | 按目录逐项做实验 |
|  |  |  |  |  |

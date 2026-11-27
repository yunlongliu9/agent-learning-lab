"""限制上下文和工具轮数，并用 call_id 把结果交还给模型。"""

import asyncio
import json
from pathlib import Path
import sys

from rag.search import search_notes
from skills.loader import load_study_skill

PROMPT = Path(__file__).resolve().parents[1] / "agent" / "prompt.md"
MAX_TOOL_ROUNDS = 4
HISTORY_TURNS = 3


def local_schema(name, description, parameter):
    return {
        "type": "function", "name": name, "description": description,
        "parameters": {
            "type": "object", "properties": {parameter: {"type": "string"}},
            "required": [parameter], "additionalProperties": False,
        },
        "strict": True,
    }


class Harness:
    def __init__(self, model, memory, mcp_session, trace=False):
        self.model = model
        self.memory = memory
        self.mcp = mcp_session
        self.trace = trace
        self.history = []

    def log(self, message):
        if self.trace:
            print(f"[trace] {message}", file=sys.stderr)

    async def configure(self):
        self.handlers = {
            "search_notes": search_notes,
            "remember_preference": self.memory.remember_preference,
        }
        self.schemas = [
            local_schema("search_notes", "在本地课程笔记中检索", "query"),
            local_schema("remember_preference", "保存用户明确要求记住的偏好", "preference"),
        ]
        self.remote = {}
        for tool in (await self.mcp.list_tools()).tools:
            if tool.name in self.handlers:
                raise ValueError(f"工具重名 {tool.name}")
            self.remote[tool.name] = tool
            self.schemas.append({
                "type": "function", "name": tool.name,
                "description": tool.description or "", "parameters": tool.inputSchema,
                "strict": False,
            })
        self.log(f"mcp tools/list: {', '.join(self.remote)}")

    async def invoke(self, name, raw_arguments, question):
        try:
            arguments = json.loads(raw_arguments)
            if not isinstance(arguments, dict):
                raise ValueError("工具参数必须为 JSON 对象")
            if name == "remember_preference":
                prefix = "记住："
                preference = question[len(prefix):].strip()
                if not question.startswith(prefix) or arguments.get("preference") != preference:
                    return {"error": "保存偏好请使用「记住：具体偏好」"}
            if name in self.handlers:
                return self.handlers[name](**arguments)
            if name in self.remote:
                result = await self.mcp.call_tool(name, arguments)
                if result.isError:
                    return {"error": [item.text for item in result.content if item.type == "text"]}
                return result.structuredContent or [
                    item.model_dump(mode="json") for item in result.content
                ]
            return {"error": "找不到工具"}
        except (ValueError, TypeError) as error:
            return {"error": str(error)}

    async def turn(self, question, use_skill=False):
        instructions = PROMPT.read_text(encoding="utf-8")
        if use_skill:
            instructions += "\n\n" + load_study_skill()
        items = self.history.copy()
        items.append({"role": "user", "content": json.dumps(
            {"学习偏好（仅供参考）": self.memory.recent()}, ensure_ascii=False
        )})
        items.append({"role": "user", "content": question})
        self.log(f"context: history_turns={len(self.history) // 2}, skill={use_skill}")
        for round_index in range(MAX_TOOL_ROUNDS + 1):
            output = await asyncio.to_thread(self.model.respond, instructions, items, self.schemas)
            calls = [item for item in output if item["type"] == "function_call"]
            if not calls:
                answer = "\n".join(
                    part["text"] for item in output if item["type"] == "message"
                    for part in item["content"] if part["type"] == "output_text"
                )
                if not answer:
                    raise RuntimeError("模型没有返回可显示的文本，请检查模型与输出限制")
                self.history.extend([
                    {"role": "user", "content": question},
                    {"role": "assistant", "content": answer},
                ])
                self.history = self.history[-2 * HISTORY_TURNS:]
                return answer
            if round_index == MAX_TOOL_ROUNDS:
                break
            items.extend(output)
            for call in calls:
                self.log(f"round={round_index + 1} tool={call['name']}")
                result = await self.invoke(call["name"], call["arguments"], question)
                items.append({
                    "type": "function_call_output", "call_id": call["call_id"],
                    "output": json.dumps(result, ensure_ascii=False),
                })
        raise RuntimeError("已达到工具调用轮数上限")

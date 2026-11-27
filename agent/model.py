"""Responses API 与可复现的离线模型使用同一种返回结构。"""

import json
import os
import urllib.error
import urllib.request


class OpenAIModel:
    def __init__(self):
        self.key = os.environ.get("OPENAI_API_KEY")
        if not self.key:
            raise ValueError("请设置 OPENAI_API_KEY，或运行 python main.py --demo")
        self.model = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")

    def respond(self, instructions, items, tools):
        payload = {
            "model": self.model, "instructions": instructions, "input": items,
            "tools": tools, "store": False, "max_output_tokens": 1200,
        }
        request = urllib.request.Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps(payload).encode(),
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                return json.load(response)["output"]
        except urllib.error.HTTPError as error:
            raise RuntimeError(f"OpenAI 请求失败（HTTP {error.code}）") from error


class DemoModel:
    """脚本化模型用于观察 Harness。它不会理解任意问题。"""

    def respond(self, instructions, items, tools):
        question = next(item["content"] for item in reversed(items) if item.get("role") == "user")
        outputs = []
        for item in reversed(items):
            if item.get("role") == "user":
                break
            if item.get("type") == "function_call_output":
                outputs.append(item["output"])
        if outputs:
            return self.message("\n".join(reversed(outputs)))
        if question.startswith("记住："):
            return [self.call("remember_preference", {"preference": question.partition("：")[2].strip()})]
        if "进度" in question or "还剩" in question:
            return [self.call("course_progress", {"completed": 2})]
        return [self.call("search_notes", {"query": question})]

    @staticmethod
    def call(name, arguments):
        return {"type": "function_call", "call_id": "demo_" + name,
                "name": name, "arguments": json.dumps(arguments)}

    @staticmethod
    def message(value):
        return [{"type": "message", "content": [{"type": "output_text", "text": value}]}]

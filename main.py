import argparse
import asyncio
from pathlib import Path
import sys

from agent.model import DemoModel, OpenAIModel
from harness.runtime import Harness
from mcp_tools.client import connect
from memory.store import Memory


async def run(args):
    model = DemoModel() if args.demo else OpenAIModel()
    memory = Memory(args.db)
    async with connect() as session:
        harness = Harness(model, memory, session, trace=args.trace)
        await harness.configure()
        try:
            if args.question:
                print(await harness.turn(args.question, args.skill))
                return
            if args.demo:
                for question in ("RAG 如何检索？", "已完成 2 课，查进度", "记住：先看代码"):
                    print(f"\n> {question}\n{await harness.turn(question, args.skill)}")
                print(f"\nSQLite 中的偏好：{memory.recent()}")
                return
            print("输入问题开始，输入 /exit 退出。用 /study 开头为本轮加载学习 Skill。")
            while True:
                question = (await asyncio.to_thread(input, "> ")).strip()
                if question == "/exit":
                    return
                if question.startswith("/study "):
                    print(await harness.turn(question.removeprefix("/study ").strip(), True))
                elif question:
                    print(await harness.turn(question, args.skill))
        except EOFError:
            return
        except (OSError, RuntimeError) as error:
            print(f"运行失败：{error}", file=sys.stderr)
            raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description="最小 AI Agent 学习实验室")
    parser.add_argument("question", nargs="?")
    parser.add_argument("--demo", action="store_true", help="用固定脚本驱动真实本地工具")
    parser.add_argument("--skill", action="store_true", help="加载学习 Skill")
    parser.add_argument("--trace", action="store_true", help="显示上下文与工具调用")
    parser.add_argument("--db", type=Path, default=Path(".agent-data/memory.sqlite3"))
    args = parser.parse_args()
    try:
        asyncio.run(run(args))
    except (KeyboardInterrupt, ValueError) as error:
        print(error or "已退出", file=sys.stderr)
        raise SystemExit(130 if isinstance(error, KeyboardInterrupt) else 2)


if __name__ == "__main__":
    main()

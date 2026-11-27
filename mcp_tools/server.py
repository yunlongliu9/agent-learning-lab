from typing import TypedDict

from mcp.server.fastmcp import FastMCP

server = FastMCP("agent-learning-lab")


class Progress(TypedDict):
    completed: int
    total: int
    remaining: int


@server.tool()
def course_progress(completed: int) -> Progress:
    """按已完成的课数计算进度。课程共 6 节，请从用户输入获取已完成数量。"""
    total = 6
    if not 0 <= completed <= total:
        raise ValueError("completed 必须在 0 到 6 之间")
    return {"completed": completed, "total": total, "remaining": total - completed}


if __name__ == "__main__":
    server.run(transport="stdio")

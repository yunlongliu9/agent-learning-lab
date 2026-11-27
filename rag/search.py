"""用中文子串和英文词做关键词检索，按命中数排序。"""

import re
from pathlib import Path

KNOWLEDGE = Path(__file__).with_name("knowledge")


def search_notes(query: str) -> dict:
    terms = set(re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]{2}", query.lower()))
    ranked = []
    for path in sorted(KNOWLEDGE.glob("*.md")):
        for paragraph in path.read_text(encoding="utf-8").strip().split("\n\n"):
            score = sum(term in paragraph.lower() for term in terms)
            if score:
                ranked.append((score, path.name, paragraph[:800]))
    ranked.sort(key=lambda hit: -hit[0])
    return {"matches": [{"source": source, "text": content} for _, source, content in ranked[:3]]}

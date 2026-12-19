"""离线检查两个工具的路由结果。Python 3.9+，无需联网。"""

from itertools import product
import json
from pathlib import Path


def checks(a, b, reply):
    """逐步收紧同一条验收规则。每一列都包含前面各列的要求。"""
    if (type(a) is not int or type(b) is not int or
            not 0 <= a <= 255 or not 0 <= b <= 255):
        raise ValueError("输入必须为 0..255 的整数")
    if not isinstance(reply, dict) or set(reply) != {"tool", "score"}:
        return False, False, False, False
    tool, score = reply["tool"], reply["score"]
    if tool not in ("A", "B") or type(score) is not int or not 0 <= score <= 255:
        return False, False, False, False
    upper = score >= a and score >= b
    source = upper and score in (a, b)
    bound = source and score == (a if tool == "A" else b)
    tie = bound and (a != b or tool == "A")
    return upper, source, bound, tie


def demo():
    cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
    print("样例                上界  来源  绑定  并列")
    for row in cases:
        result = checks(row["a"], row["b"], row["reply"])
        print(f"{row['kind']:16}", "  ".join("通过" if x else "失败" for x in result))

    routers = {
        "固定 A 和 255": lambda a, b: {"tool": "A", "score": 255},
        "最高分配给 A": lambda a, b: {"tool": "A", "score": max(a, b)},
        "同分时选 B": lambda a, b: {"tool": "A" if a > b else "B", "score": max(a, b)},
        "同分时选 A": lambda a, b: {"tool": "A" if a >= b else "B", "score": max(a, b)},
    }
    print("\n每个路由器各运行 65,536 组输入。四列顺序同上。")
    results = {}
    for name, route in routers.items():
        counts = [0, 0, 0, 0]
        for a, b in product(range(256), repeat=2):
            flags = checks(a, b, route(a, b))
            for i, passed in enumerate(flags):
                counts[i] += passed
        print(name, *counts, sep="\t")
        results[name] = counts
    return results


if __name__ == "__main__":
    demo()

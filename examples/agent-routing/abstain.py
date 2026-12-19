"""两个工具都可用。最高分达到 60 就必须选一个最高分工具，否则不调用。"""
from itertools import product

THRESHOLD = 60


def check_call(scores, tool):
    """只检查已经发生的调用。None 表示未调用。"""
    return tool is None or (
        isinstance(tool, str)
        and tool in scores
        and scores[tool] == max(scores.values()) >= THRESHOLD
    )


def check_when(scores, tool):
    """当且仅当最高分小于阈值时才允许放弃。"""
    return (tool is None) == (max(scores.values()) < THRESHOLD)


def counts():
    weak = full = missed = 0
    for a, b in product(range(101), repeat=2):
        scores = {"A": a, "B": b}
        tool = None  # 故意模拟一个从不调用工具的选择器。
        weak += check_call(scores, tool)
        full += check_call(scores, tool) and check_when(scores, tool)
        missed += tool is None and (a >= THRESHOLD or b >= THRESHOLD)
    return weak, full, missed


if __name__ == "__main__":
    weak, full, missed = counts()
    print("仅核对已经发生的调用，通过", weak)
    print("再核对应不应该调用，通过", full)
    print("本应调用却没调用的输入有", missed, "组")

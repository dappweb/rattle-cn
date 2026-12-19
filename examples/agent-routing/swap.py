"""对调两个候选分数，分别检查最高分、绑定与交换性质。"""
from itertools import product


def fixed(a, b):
    return {"tool": "A", "score": max(a, b)}


def higher(a, b):
    return {"tool": "A" if a >= b else "B", "score": max(a, b)}


def lower(a, b):
    return {"tool": "A" if a <= b else "B", "score": min(a, b)}


def counts(route):
    total = top = bound = swap = 0
    for a, b in product(range(256), repeat=2):
        if a == b:
            continue
        total += 1
        r = route(a, b)
        s = route(b, a)
        top += r["score"] == max(a, b)
        bound += r["score"] == {"A": a, "B": b}[r["tool"]]
        swap += r["tool"] != s["tool"] and r["score"] == s["score"]
    return total, top, bound, swap


if __name__ == "__main__":
    for route in (fixed, higher, lower):
        print(route.__name__, *counts(route))

"""同样的比较，换成不同的 JSON 类型。只使用标准库。"""
import json

from route_eval import checks


def compare(raw):
    reply = json.loads(raw)
    # 故意只判等，让布尔值和浮点数有机会混进来。
    naive = reply == {"tool": "A", "score": 1}
    strict = checks(1, 0, reply)[-1]
    return naive, strict


if __name__ == "__main__":
    print("JSON 值    只判等  按契约")
    for token in ("1", "true", "1.0", '"1"', "null", "false", "0", "2"):
        raw = '{"tool":"A","score":' + token + "}"
        print(f"{token:8}", *compare(raw), sep="\t")

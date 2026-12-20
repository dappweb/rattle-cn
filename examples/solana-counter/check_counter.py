"""Read-only comparison for one known Counter on Solana Devnet. Python 3.9+."""
import argparse
import base64
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
URL = "https://api.devnet.solana.com"
PROGRAM = "5kbvAcXT4Mr9jKdvx5MBMuSC6HCGFb2JvaFtHWKzhHW7"
PROGRAM_DATA = "2XSHKcGwE2aa7x4H2mVbugsbCdgnLR9N8S3mwKAJ83Mc"
LOADER = "BPFLoaderUpgradeab1e11111111111111111111111"
OLD = "776da2433fdcb814fc0782052450015e97f1450a"
NEW = "f8f0eee584b57490a6821973b0a8f91bdc2fa01c"
VERSIONS = {"A": (OLD, OLD), "B": (OLD, NEW), "C": (NEW, NEW)}
QUERY = {"jsonrpc": "2.0", "id": 1, "method": "getMultipleAccounts",
         "params": [[PROGRAM, PROGRAM_DATA],
                    {"encoding": "jsonParsed", "commitment": "finalized"}]}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def read_data(name):
    return json.loads((HERE / "data" / name).read_text(encoding="utf-8"))


def fetch():
    """The only network operation. No key, account login or submission."""
    request = urllib.request.Request(URL, data=json.dumps(QUERY).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=15) as response:
        body = json.load(response)
    return {"network": "devnet", "rpc": URL,
            "observed_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "request": QUERY, "response": body}


def to_elf(encoded):
    raw = base64.b64decode(encoded, validate=True)
    require(raw.startswith(b"\x7fELF") and len(raw) >= 64, "未读到完整的 ELF 文件头")
    return raw


def valid_slot(n):
    return type(n) is int and n > 0


def parse_snapshot(snapshot):
    require(snapshot["network"] == "devnet" and snapshot["rpc"] == URL
            and snapshot["request"] == QUERY, "查询对象、网络或参数不符")
    stamp = dt.datetime.fromisoformat(snapshot["observed_at"].replace("Z", "+00:00"))
    require(stamp.tzinfo is not None, "记录时间缺少时区")
    response = snapshot["response"]
    require(response.get("jsonrpc") == "2.0" and response.get("id") == 1
            and "error" not in response, "RPC 没有返回有效结果")
    result = response["result"]
    slot = result["context"]["slot"]
    require(valid_slot(slot), "读取 slot 无效")
    program, data = result["value"]
    for account, role, executable in [(program, "program", True),
                                      (data, "programData", False)]:
        require(account and account["owner"] == LOADER and account["executable"] is executable
                and account["data"]["program"] == "bpf-upgradeable-loader"
                and account["data"]["parsed"]["type"] == role,
                "账户不存在或与预期 Loader 类型不符")
    require(program["data"]["parsed"]["info"]["programData"] == PROGRAM_DATA,
            "程序与 ProgramData 不对应")
    info = data["data"]["parsed"]["info"]
    require(valid_slot(info["slot"]) and info["slot"] <= slot, "部署 slot 无效")
    authority = info["authority"]
    require(authority is None or (isinstance(authority, str) and
            re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}", authority)), "升级权限字段无效")
    encoded, fmt = info["data"]
    require(fmt == "base64", "返回数据编码不符")
    elf = to_elf(encoded)
    return {"network": "devnet", "rpc": URL, "commitment": "finalized",
            "observed_at": snapshot["observed_at"], "read_slot": slot,
            "deployment_slot": info["slot"], "program": PROGRAM,
            "program_data": PROGRAM_DATA, "upgrade_authority": authority,
            "upgradeable": authority is not None, "size": len(elf), "sha256": digest(elf)}, elf


def first_difference(x, y):
    for index, (a, b) in enumerate(zip(x, y)):
        if a != b:
            return index
    return None if len(x) == len(y) else min(len(x), len(y))


def bundled():
    records = read_data("builds.json")["builds"]
    require([item["id"] for item in records] == list(VERSIONS), "样本清单有误")
    for item in records:
        rev, cc = VERSIONS[item["id"]]
        require((item["source_revision"], item["compiler_revision"]) == (rev, cc),
                "源码或编译器版本标签不符")
        source = (HERE / "sources" / ("counter-" + rev[:7] + ".rt")).read_bytes()
        raw = to_elf(item.pop("elf_base64"))
        require(item["size"] == len(raw) and item["sha256"] == digest(raw)
                and item["source_sha256"] == digest(source), "本地样本长度或摘要不符")
        yield item, raw


def compare(snapshot, mode, artifact=None):
    chain, deployed = parse_snapshot(snapshot)
    if artifact is not None:
        raw = artifact.read_bytes()
        require(raw.startswith(b"\x7fELF") and len(raw) >= 64, "本地文件缺少 ELF 文件头")
        samples = [({"id": "local", "size": len(raw), "sha256": digest(raw)}, raw)]
    else:
        samples = bundled()
    comparisons = []
    for metadata, raw in samples:
        offset = first_difference(raw, deployed)
        comparisons.append(dict(metadata, exact_match=offset is None,
                                first_difference_offset=offset))
    return {"schema": "counter-lab/1", "mode": mode, "comparison": "strict_full_bytes",
            "chain": chain, "results": comparisons,
            "matching_ids": [r["id"] for r in comparisons if r["exact_match"]]}


def main(argv=None):
    parser = argparse.ArgumentParser(description="只读比对固定的 Devnet Counter，默认离线")
    parser.add_argument("--live", action="store_true", help="读取一次公开的 Devnet RPC")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出，便于集成")
    parser.add_argument("--artifact", type=Path, help="只比对指定本地 ELF 文件，不执行它")
    args = parser.parse_args(argv)
    try:
        report = compare(fetch() if args.live else read_data("devnet.json"),
                         "live" if args.live else "snapshot", args.artifact)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, OverflowError) as err:
        print("核对失败，无法判断匹配状态。", err, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        c = report["chain"]
        print("Solana Devnet ·", report["mode"], c["observed_at"], "·", c["program"])
        print("读取 slot", c["read_slot"], "· 部署 slot", c["deployment_slot"])
        print("升级权限", c["upgrade_authority"] or "无")
        print("链上", c["size"], "字节 · SHA-256", c["sha256"])
        for item in report["results"]:
            d = item["first_difference_offset"]
            print(item["id"], item["size"], "字节 ·",
                  "完全一致" if d is None else f"首个差异在偏移 {d}（第 {d + 1} 个字节）")
        print("只核对读取时的完整字节，未检查程序逻辑。")
    return 0 if report["matching_ids"] else 1


if __name__ == "__main__":
    sys.exit(main())

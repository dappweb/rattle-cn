# 用两个数的最大值读懂第一个证明

如果有人把 `max(2, 7)` 写成返回 2，你会用一个测试抓住它。换个问题，**怎样说明任意两个 `u8` 输入都能得到较大值？** 先读完下面三处代码，再决定是否需要搭建环境。

本文跟随 Anthropic Rattle 的 [固定版本 `3237c149`](https://github.com/anthropics/rattle/commit/3237c1496bb7566637d2bacf51c67d8c984d4e56)。三个文件都在同一个库里，文件名相同的两份 `Lib.antt` 各有分工。

## 先读程序和契约

打开 [`src/lib.rt` 第 24–29 行](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/separate/a/src/lib.rt#L24-L29)。两个输入都是 0 到 255 的整数。函数在 `x < y` 时返回 `y`，其余情况返回 `x`。

- `#[total]` 要求函数不触发 panic，并在没有线程饥饿等模型假设下终止。
- `ensures { result ≡ specs.larger x y }` 规定每次正常返回时，结果都等于规格函数 `larger` 给出的值。它在证明阶段使用，不会在运行时再计算一遍。

## 再查“较大”的定义

[`specs/Lib.antt`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/separate/a/specs/Lib.antt#L8-L9) 把输入视为数学上的自然数。读 `cond (ltb x y) y x` 时，先看比较结果，再看两个候选值。

| 分支 | 程序返回 | 规格要求 | 试算 |
| --- | --- | --- | --- |
| `x < y` | `y` | `y` | `(2, 7) → 7` |
| `x ≥ y` | `x` | `x` | `(7, 2) → 7`，`(4, 4) → 4` |

右侧的数字帮助理解。证明要覆盖的是左侧两种情况，它们合起来包含全部输入。

## 最后看证明

打开 [`proofs/Lib.antt` 第 21–22 行](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/separate/a/proofs/Lib.antt#L21-L22)。编译器为 `max` 生成了一个待证目标 `returns`。证明用 `elim` 根据 `known.if-x-y.branch` 分情况，再由 `grind_qf` 在每种情况下利用已知的比较关系和等式完成推理。AnTT 负责检查证明。

### 自测

如果把程序改成永远返回 `x`，保留原来的规格，哪一行会出现反例？如果同时把规格也改成永远返回 `x`，会发生什么？

<details>
<summary>展开答案</summary>

第一行。取 `(2, 7)`，程序返回 2，规格要求 7。如果两处都改成返回 `x`，程序又满足新规格，却失去了取较大值的功能。审阅规格时，试着检查结果能否同时满足两个条件。它至少和两个输入一样大，并且一定来自这两个输入。

</details>

## 在本地复现

完成[环境准备](setup.md)后，在上游仓库根目录运行以下命令。目标名来自 [`a/BUILD.bazel`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/separate/a/BUILD.bazel)。它会构建整个库，包含 `max` 的证明检查。

```bash
cd rattle
bazel build //tests/programs/separate/a:a
```

构建成功时不一定有逐条证明日志。记录退出状态、所用提交和任何公理提示。构建失败时先区分环境错误和待证目标，不能把下载失败当作反例。

**可信边界**　证明针对编译器中间表示和指定规格。源码前端、证明检查器及机器模型都有可信假设。上游处于研究预览阶段，存在已知缺陷。仅在隔离环境中处理可信示例，勿用于生产或判断陌生代码是否安全。

继续阅读 [契约与证明指南](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md#proofs) 和 [上游可信边界说明](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)。

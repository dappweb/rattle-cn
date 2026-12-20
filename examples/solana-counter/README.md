# 同一个 Counter，为什么编译出三种大小？

Rattle 中文社区 · Solana 实验 01　[社区首页](https://rattle.dappweb.ai/) · [上游编译器](https://github.com/RattleSolana/rattlec) · [验证页面](https://www.rattlesolana.xyz/compiler/verify)

**[下载仓库 ZIP](https://github.com/dappweb/rattle-cn/archive/refs/heads/main.zip)**，解压后用浏览器打开 `examples/solana-counter/index.html`。如果已经拿到单独的实验包，直接打开 `solana-counter/index.html` 即可。网页能完全离线使用，不需要钱包或开发环境。

先选 B，再选 A。两次输入同一份 `counter.rt`，一次只得到 2,424 字节，另一次却能把链上的 4,728 字节原样重建。变的只有编译器。再选 C，就能看到更换源码的影响。

**English quick start**　[Download the ZIP](https://github.com/dappweb/rattle-cn/archive/refs/heads/main.zip), extract it and open `examples/solana-counter/index.html` offline. Compare B and A to isolate the compiler change. Only A matches all 4,728 bytes in the [Devnet snapshot](data/report.json). The program can still be upgraded. The tutorial is in Chinese.

本例中，Counter 是一个把账户里存放的计数加一的程序。我们只编译它，读取 Devnet 上已经部署的程序字节并比对。没有调用计数器，也没有更改计数。

## 把两个变量分开

| 组 | counter.rt 源码 | 编译器 | 文件大小 | 与快照比较 |
| --- | --- | --- | ---: | --- |
| A | 776da24 | rattle-svm 776da24 | 4,728 字节 | 全部一致 |
| B | 776da24 | rattlec v0.4.0 | 2,424 字节 | 首个差异在偏移 24 |
| C | f8f0eee | rattlec v0.4.0 | 2,256 字节 | 首个差异在偏移 24 |
| D | f8f0eee | rattle-svm 776da24 | 无产物 | 第 22 行遇到 struct，编译停止 |

A → B 只换编译器，少了 2,304 字节。B → C 只换源码，少了 168 字节。旧版按偏移读写，新版用结构体字段。偏移从 0 开始，偏移 24 是第 25 个字节，链上为十六进制 E0，B、C 都是 00。文件小不能直接推出运行更快，字节相同也不能推出逻辑正确。

两份上游源码原样收录在 [sources/](sources/)。[旧版](https://github.com/RattleSolana/rattlec/blob/776da2433fdcb814fc0782052450015e97f1450a/examples/counter.rt)和[新版](https://github.com/RattleSolana/rattlec/blob/f8f0eee584b57490a6821973b0a8f91bdc2fa01c/examples/counter.rt)的文件名相同，提交号不同。[v0.4.0](https://github.com/RattleSolana/rattlec/releases/tag/v0.4.0) 将编译器改名为 rattlec。这里旧版用完整提交号定位，不能直接拿同名版本标签替代。

## 在网页上复现

1. 打开 [Rattle Solana Verify](https://www.rattlesolana.xyz/compiler/verify)，选 Devnet。输入 `5kbvAcXT4Mr9jKdvx5MBMuSC6HCGFb2JvaFtHWKzhHW7`。注意，[上游 README](https://github.com/RattleSolana/rattlec/tree/f8f0eee584b57490a6821973b0a8f91bdc2fa01c#live-on-devnet) 还列有另一个以 2Nxj 开头的 Counter，本实验固定使用早期部署的 5kbv 地址。
2. 用默认编辑器中的 counter.rt 验证。采样时，页面显示从偏移 24 开始不一致，编译栏为 2,256 字节。其 SHA-256 与 C 相同。
3. 在样例菜单的 **Deployed on devnet** 分组里选 **Counter**，核对地址没变。采样时提示历史编译器 776da24 构建的 4,728 字节全匹配，并标明仍可升级。下方 Compiled 栏的 2,424 字节与 B 的摘要一致。
4. 分开读这两处信息。按照[验证说明](https://www.rattlesolana.xyz/docs/verification)，网页可以回退到历史编译器。匹配的是 A，不能把 B 栏的摘要当作匹配文件的摘要。网站或链上数据有变化时，以新的读取结果为准。

## 用 Python 独立核对

解压后进入含 `check_counter.py` 的目录。需要 Python 3.9 或更高版本，只用标准库。默认读本地快照，直接运行不会联网。

```sh
python3 -B check_counter.py
python3 -B check_counter.py --json
python3 -B -m unittest -v
```

脚本读取快照和三个样本，检查每份源码、产物的摘要，逐个比较完整文件。它不加载或执行 .so。离线检查使用归档样本，要从源码重建请继续看下一节。

如需重新读取，执行下面的命令。它只向固定的 [Solana Devnet RPC](https://solana.com/docs/rpc/http/getmultipleaccounts) 发一次 getMultipleAccounts，请求同一个 finalized 上下文中的 Program 和 ProgramData。它不会改写快照。

```sh
python3 -B check_counter.py --live --json
```

- 退出码 0 表示至少一份样本完全匹配，请读 `matching_ids` 确认具体是哪一份。使用 `--artifact` 时只比较指定文件。
- 退出码 1 表示得到数据但没有完全匹配的样本。脚本保留所有尾部零字节。网页可能允许零填充，在其他案例中结果可能不同。
- 退出码 2 表示未能完成核对。网络异常不会自动改用本地快照，程序不存在、账户关系改变或编码异常也会停止。此时匹配状态未知。

## 可选 · 从两个固定提交重建

在方便清理的独立开发目录中运行以下命令。需要 Git、Cargo、Rust 和 Python。首次下载上游仓库需要网络。本次使用 macOS arm64 与 rustc 1.100.0，两个编译器均通过锁文件离线构建。下列命令以实验包目录为起点，请在新目录执行，避免与已有同名文件冲突。

```sh
old=776da2433fdcb814fc0782052450015e97f1450a
new=f8f0eee584b57490a6821973b0a8f91bdc2fa01c
git clone --no-checkout https://github.com/RattleSolana/rattlec.git upstream
git -C upstream worktree add --detach ../old "$old"
git -C upstream worktree add --detach ../new "$new"
cargo build --locked --offline --release --manifest-path old/compiler/Cargo.toml --bin rattle-svm --target-dir target-old
cargo build --locked --offline --release --manifest-path new/compiler/Cargo.toml --bin rattlec --target-dir target-new
target-old/release/rattle-svm build old/examples/counter.rt -o A.so
target-new/release/rattlec build old/examples/counter.rt -o B.so
target-new/release/rattlec build new/examples/counter.rt -o C.so
python3 -B check_counter.py --artifact A.so
```

再分别运行以下命令。按这个快照，B 和 C 各返回 1。最后一条单独展示 D 的预期编译错误。

```sh
python3 -B check_counter.py --artifact B.so
python3 -B check_counter.py --artifact C.so
target-old/release/rattle-svm build new/examples/counter.rt -o D.so
```

## 证据和适用范围

[查看程序](https://explorer.solana.com/address/5kbvAcXT4Mr9jKdvx5MBMuSC6HCGFb2JvaFtHWKzhHW7?cluster=devnet) · [链上快照](data/devnet.json) · [构建样本](data/builds.json) · [机器可读报告](data/report.json) · [程序部署说明](https://solana.com/docs/programs/deploying)

| 字段 | 快照记录 |
| --- | --- |
| 读取时间 | 2026-12-19 21:36:43 UTC，2026-12-20 05:36:43 北京时间 |
| 读取 slot | 534918611 |
| 上次部署 slot | 534600340 |
| 关联 ProgramData | `2XSHKcGwE2aa7x4H2mVbugsbCdgnLR9N8S3mwKAJ83Mc` |
| 升级权限 | 仍存在，公开地址见报告的 `chain.upgrade_authority` |
| 链上文件 SHA-256 | `dd15f79609900315e957f2574196982e0e5d3335a713603edd9d3fa9188dfd3f` |

给 AI Agent 的练习是分别回答三个问题。它读的是快照还是实时结果？哪一个编译版本命中？程序还能升级吗？本报告的答案是 `snapshot`、`A` 和 `true`。如果下次读到不同版本、权限变化或无法读取，保留差异交由维护者复核。不要把匹配字段接到交易或签名开关。

比较依赖采样时的公共 RPC 和本地存档，不能单独证明来源真实性。这里未运行 AnTT 证明检查器，未检查业务逻辑、权限设计或运行结果，也未发送交易。

DappWeb 独立维护，AI 辅助撰写。与 Rattle Solana、Anthropic、Solana 基金会无隶属关系。示例和归属见 [NOTICE](NOTICE) 及 [Apache 2.0 许可](LICENSE)。

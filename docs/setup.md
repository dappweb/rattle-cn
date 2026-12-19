# 在 Linux 上搭建 Rattle 与 AnTT

想先体验证明检查，可以只构建 AnTT，检查一个教学文件。要验证 [`max` 练习](first-proof.md)里的 Rattle 函数，还需完成编译器自举。以下步骤按上游固定版本整理，时间和资源均为上游估计。

| 目标 | 推荐准备 | 预计构建时间 |
| --- | --- | --- |
| [单独构建 AnTT](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/README.md#getting-started) | x86-64 Linux、Rustup、C 编译器，约 9 GiB 内存 | 约 15 分钟 |
| [从源码构建 Rattle](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source) | x86-64 Linux、AVX2、12 核、32 GiB 内存，基本使用约需 10 GB 磁盘 | 约 4–6 小时 |

> 上游是未经安全审计的研究预览。请使用能联网的隔离开发环境和自己控制的缓存，只运行已审阅、可信的项目。完整测试套件另需约 100 GB 磁盘，本教程只选取小目标。

## 1. 固定源码版本

准备 Git、GCC 和 [Rustup](https://rustup.rs/)。以下命令从一个空的工作目录开始，保留整个仓库，包括 `x86-model`。后续每组命令均从克隆得到的仓库根目录执行，括号内的目录切换只在该组内生效。

```bash
git clone https://github.com/anthropics/rattle.git
cd rattle
git switch --detach 3237c1496bb7566637d2bacf51c67d8c984d4e56
git rev-parse HEAD
uname -sm
gcc --version
rustup --version
free -h
df -h .
```

核对提交号和 `Linux x86_64`。若在 Apple Silicon 上学习，建议使用自己可控的 x86-64 Linux 主机。进入 `antt` 后，Rustup 会按项目的 [工具链文件](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/rust-toolchain.toml) 选择 Rust 版本。

## 2. 先检查一个 AnTT 文件

```bash
(
  set -e
  cd antt
  cargo build --release -p antt -p antt-core
  export PATH="$PWD/target/release:$PATH"
  ANTT_CACHE_DIR=$(mktemp -d)
  export ANTT_CACHE_DIR
  cd docs/primer
  antt check src/Toy.antt
)
```

观察最后一条命令的退出状态。返回 0 表示所选文件在当前检查器和依赖下通过。[`Toy.antt`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs/primer/src/Toy.antt) 演示如何从代数规则推导结论。教程同目录的 `Holes.antt` 故意留有未完成的证明，所以检查整个目录会得到不同结果。详见 [AnTT 入门指南](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/docs/primer.md)。

## 3. 构建 Rattle 编译器

先确认 CPU 暴露了 `avx2`，Bash 至少为 4.4、GNU coreutils 至少为 8.31。将 [Bazelisk](https://bazel.build/install/bazelisk) 安装为 `bazel`，让它读取项目指定的 Bazel 版本。

```bash
grep -m1 -ow avx2 /proc/cpuinfo
bash --version | head -n 1
sort --version | head -n 1
command -v bazel
```

缺少任何一项时先补齐环境。自举脚本会构建 AnTT，若只需要 Rattle，可从第 1 步直接跳到本节。

```bash
(
  set -e
  cd rattle
  (cd ../antt && rustup target add x86_64-unknown-linux-musl)
  ./bootstrap.sh
  test -x build/rattle
  bazel build //tests/programs/separate/a:a
  echo hello | bazel run //tests/programs/cat
)
```

自举过程可能持续一小时没有输出。成功后应能找到可执行文件 `rattle/build/rattle`，随后 Bazel 检查示例库，最后的程序应回显 `hello`。请同时核对命令退出状态。跳过证明的 `--unproved` 构建不提供上游声明的保证。

**复现记录**　请写明提交号、系统和架构、CPU 特性、可用内存、执行命令、退出状态与首条相关报错。分享前移除用户名、内部路径和凭据。检查结果受[上游已知限制](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56#security-considerations)约束，不适合生产部署。

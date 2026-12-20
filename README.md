# Rattle 中文社区

[进入网站](https://rattle.dappweb.ai/) · [互动练习](https://rattle.dappweb.ai/lab/) · [中文讨论区](https://github.com/dappweb/rattle-cn/discussions) · [贡献指南](CONTRIBUTING.md)

DappWeb 发起的独立开源学习社区。我们用小程序、反例和可复查的记录，帮助中文开发者学习 [Anthropic 的 Rattle 和 AnTT](https://github.com/anthropics/rattle)。本项目与 Anthropic 无隶属关系。

## 第一个练习

如果 `max(x, y)` 一直返回 255，它能通过所有 `u8` 输入的检查吗？

1. [在浏览器里试一试](https://rattle.dappweb.ai/lab/)，先只要求结果不小于两个输入。
2. 保持实现不变，加上「结果等于其中一个输入」，再运行一次。
3. [看看为什么只剩 511 组通过](docs/contract-example.md)，再[对照上游的程序、规格与证明](docs/first-proof.md)。

[![给契约增加条件后，返回 255 的实现仅通过 511 组检查，首个反例为 (0, 0)](docs/images/max-lab.png)](https://rattle.dappweb.ai/lab/)

互动页只在浏览器中用 JavaScript 枚举有限输入，不调用 Rattle 编译器或 AnTT 检查器。想跑上游示例，请读 [Linux 构建说明](docs/setup.md) 和[术语表](docs/glossary.md)。上游是存在已知缺陷的研究预览，仅在隔离环境中运行可信示例。参阅[上游限制](https://github.com/anthropics/rattle#security-considerations)。

## 把练习用到 Agent 工具选择

A 得 40 分，B 得 90 分。如果返回的分数是 90，却选了工具 A，只检查最大值就会漏掉这次错误。[运行离线路由实验](examples/agent-routing/)可以比较四种验收规则。示例只用 Python 标准库，数据为合成样例，运行时不调用大模型。

可以从[掘金上的交换测试](https://juejin.cn/post/7720577043797278774)读起，再[打开中文 Jupyter 笔记](examples/agent-routing/agent-lab.ipynb)，动手检查同分规则、JSON 字段类型和并发调用的结果配对。

## 复现 Solana Devnet 上的 Counter

同一份源码用两个编译器构建，为什么一个文件有 4,728 字节，另一个只有 2,424 字节？[打开中文 Counter 实验](examples/solana-counter/)，先对照三份构建和一次编译失败，再用 Python 逐字节核对 Devnet 快照。离线练习无需钱包。实验使用独立项目 [Rattle Solana](https://www.rattlesolana.xyz/) 的工具链，字节匹配只说明本次构建与快照一致。

## 参与

欢迎提交[提问与纠错](https://github.com/dappweb/rattle-cn/issues/new?template=question.yml)、[复现报告](https://github.com/dappweb/rattle-cn/issues/new?template=reproduce.yml)或一组能说明某条契约为什么必要的反例。发布前请删除隐私信息。

## 开发站点

使用 Node.js 22 或更高版本、npm 和 Python 3。预览已生成的站点只需运行最后一条命令。

```sh
npm ci --ignore-scripts
npm run build
npm test
npm run preview
```

访问 [localhost:8080](http://localhost:8080/)。文章源稿在 `docs/`，模板在 `src/`，构建脚本在 `scripts/`。`public/` 包含可直接部署的 HTML、站点地图、样式、脚本和图片。修改正文或模板后请重新构建并一同提交生成文件。维护者发布时应保留线上 IndexNow 验证文件，本地预览无需此文件。

自动检查覆盖六种练习组合、站内链接、规范网址、站点地图、爬虫规则和部署域名。上游程序的构建、证明检查与站点测试独立。

## 许可

本仓库的原创内容使用 [Apache-2.0](LICENSE)。上游源码与第三方资源保留各自许可。部分内容由 AI 辅助撰写，欢迎以固定版本的源码为依据提出修订。

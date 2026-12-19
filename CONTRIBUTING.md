# 参与 Rattle 中文社区

[Rattle 中文社区](https://rattle.dappweb.ai/) 由 DappWeb 发起，独立维护中文资料与练习。这里的讨论和合并仅代表社区，与 Anthropic 官方项目相互独立。

## 选一种参与方式

- **提问或纠错**　先[搜索已有讨论](https://github.com/dappweb/rattle-cn/issues)，再用[中文提问与纠错表单](https://github.com/dappweb/rattle-cn/issues/new?template=question.yml)。附上页面链接、看不懂的原句或出错的步骤。有修改建议可以直接提 PR。
- **分享复现结果**　填写[复现报告](https://github.com/dappweb/rattle-cn/issues/new?template=reproduce.yml)。跑通、卡住或得到不同结果都值得记录。
- **贡献练习**　用一个小例子说明要保证什么、哪些输入允许出现、怎样检查结果。给出一个违反规则的输入或改动，让读者了解证明的边界。附上参考解答和实际运行记录，未运行的部分请标明。

## 让别人能复查

引用 [Rattle 与 AnTT 上游仓库](https://github.com/anthropics/rattle) 时，可在对应文件页按 `y` 取得固定到提交的链接，或在上游源码目录运行 `git rev-parse HEAD`。若使用社区分支或预编译包，也请写明来源和版本。

报告里区分「读过源码」「构建成功」「运行过示例」和「检查过证明」。例如，用 `--unproved` 构建后看到正确输出，只能说明这个输入的运行结果。注明实际检查的契约、假设及未覆盖的情况。

Issue 和 PR 对所有人公开。请删去密钥、令牌、个人信息、内部地址及私有代码。遵守[上游研究预览的使用限制](https://github.com/anthropics/rattle#security-considerations)，仅使用来源可信、内容已审阅的示例。

## 提交改动

1. Fork 仓库，在自己的分支上完成一项改动。沿用已有的目录结构和术语。
2. 修改站点时，在仓库根目录执行 `npm ci --ignore-scripts`、`npm run build` 和 `npm test`，提交更新后的 `public/` 文件。再用 `npm run preview` 启动预览，打开 [localhost:8080](http://localhost:8080/) 检查受影响的页面和链接。静态检查不涵盖 Rattle 证明。
3. 向 `dappweb/rattle-cn` 的 `main` 分支提交 PR，简述原因、验证结果和仍需复核的内容。纯文字纠错写明原句和依据即可。

本仓库采用 [Apache-2.0](LICENSE)。请仅提交有权分享的材料，引用或改写第三方内容时附上来源，遵循原许可并保留必要声明。

# 发布流程

`0.2.0b1` 为单机研究和试用的公开测试版。

本版自有代码采用 [GRiTS 非商业软件许可 1.0](../LICENSE)，数据来源声明见 [NOTICE](../NOTICE.md)。Landsat 与 Resolver 保持独立分工。
公开仓库为 https://github.com/ottoKae/LandSat-GRiTS 。推送 main 或版本标签会触发四组 CI。
首次 `v0.2.0b1` 标签的四组检查全部通过后，工作流使用同次 CI 构建物自动发布 GitHub 预发行版。
工作流不自动推送代码、创建标签或上传 PyPI。

## 本地检查

公开推送前，先在本机审阅 `git diff --cached`，核对提交和标签采用要公开的显示名与
GitHub noreply 邮箱。在创建提交、标签后和推送前均可运行以下命令。暂存区检查使用
Git 已记录的文件内容，历史身份检查覆盖本地分支和标签可达的作者、提交者及标签创建者邮箱。

GitHub 生成的双亲合并提交有一项限定例外。仅当作者为 `ottoKae`、邮箱与维护者批准的
公开地址一致、提交者为 GitHub 服务身份且 GitHub 签名验证通过时，才允许该地址作为作者邮箱。
普通提交、提交者、标签创建者、文件和发行包仍执行原检查。检查脚本只保存用于比对的邮箱摘要。

验签使用 Git、GnuPG 和[随源码分发的公钥](../tooling/release/github-web-flow.gpg)，在临时目录中
离线执行。公钥取自 [GitHub 官方签名公钥](https://github.com/web-flow.gpg)，指纹为
`968479A1AFF927E37D1A566BB5690EEEBB952194`。验签失败时保留拦截，密钥轮换后按
[GitHub 签名说明](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification)
复核新指纹和旧合并提交。

```sh
uv run --locked python tooling/release/check_artifacts.py --git-index . --git-history .
```

首次公开已有历史的仓库时，还需审阅旧版本文件、提交说明、截图和历史发行附件。
推送后才执行的 CI 无法阻止首次披露。曾经发布的资料还可能保留在旧提交链接、
fork、工作流运行或他人下载的副本中。

```sh
uv sync --locked --extra dev
uv run --locked ruff check src tests examples tooling/release tooling/validation
uv run --locked python -c "from pathlib import Path; Path('.test-tmp').mkdir(exist_ok=True)"
uv run --locked pytest -p no:cacheprovider --basetemp .test-tmp/release-run
uv build --out-dir .test-tmp/release-dist
uv run python tooling/release/check_artifacts.py .test-tmp/release-dist
```

每次构建使用只包含当前版本的新目录。wheel 包含 Python 包、GUI 资源和许可证；
源码包额外包含测试、示例、说明、发布检查脚本和 `tooling/validation/` 校验工具。
原始影像、试点目录、运行日志和大型验收材料不进入发布包。
发布检查会扫描 wheel 和源码包中的本机路径、个人邮箱、常见密钥和签名 URL 格式。
本地配置建议使用 `*.local.yaml` 等已忽略的文件名；不要提交真实凭据。
冻结清单和本地来源记录可能包含为续传保留的绝对路径，不应直接作为公开示例上传。

将 wheel 安装到新的虚拟环境后，用该环境的 Python 执行：

```sh
python -I tooling/release/smoke_installed.py --output .test-tmp/installed-demo
```

它核对模块确实来自已安装包，运行离线两景归档，再检查本地 HTTP GUI 的资源与目录接口。
GitHub Actions 覆盖 Windows／Linux 和 Python 3.12／3.13。
标签提交必须通过四组检查后才能发布；附件包含 wheel、源码包和 SHA256SUMS。

## 文件范围

公开 Markdown 包括两份 README、变更记录、贡献指南、来源声明、[文档索引](README.md)
及其列出的使用与发布文档、`tooling/validation/README.md` 和下载技能的两个 `SKILL.md` 入口。
源码包提供技能，wheel 提供 CLI。新增 Markdown 默认由 Git 忽略。
试点记录、历史验收和临时配置按[贡献指南](../CONTRIBUTING.md#public-documentation-and-private-records)归档。
对外提供经检查的发行包；旧构建即使版本号和文件名相同，也须按官方校验和区分。
官方格网由 `landsat-grits grid` 显式下载并校验 SHA-256，不随软件包分发。

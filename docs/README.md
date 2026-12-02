# LandSat-GRiTS documentation · 文档索引

[English overview and examples](../README.md) · [中文概览与示例](../README.zh-CN.md)

The detailed guides below are in Chinese. 下表按使用任务列出中文详细指南。

| Task · 任务 | Guides · 指南 |
|---|---|
| Install and archive scenes · 安装与逐景归档 | [Quickstart · 安装与离线示例](QUICKSTART.md) · [Configure, download, resume, and verify · 配置、下载、续跑与核验](USAGE.md) |
| Read and browse observations · 读取与浏览 | [Read by WRS track and scene · 按轨道和景读取](OPTICAL_TRACKS.md) · [Local web viewer · 本地浏览器](GUI.md) · [Daily, monthly, and annual composites with the optional Resolver · 可选 Resolver 日、月、年合成](RESOLVER.md) |
| Interpret data and storage · 数据与存储 | [Sources, product levels, bands, and calibration · 来源、级别、波段与标定](SOURCES.md) · [MGRS grids, Zarr layout, and scene commits · 格网、数组与逐景提交](DESIGN.md) |
| Maintain and release · 维护与发布 | [Release process · 发布流程](RELEASE.md) · [v0.2.0b1 release notes · 首次测试版说明](RELEASE_NOTES_v0.2.0b1.md) · [Changelog · 变更记录](../CHANGELOG.md) |

## Examples and source tools · 示例与源码工具

- [Two-scene offline demo · 两景离线示例](../examples/offline_demo.py) · [Shenzhen L2 download configuration · 深圳 L2 下载配置](../examples/shenzhen_l2.yaml) · [Resolver viewer configuration · Resolver 浏览配置](../examples/resolver_year.json)
- [Contributing and running tests · 贡献与测试](../CONTRIBUTING.md) · [Full-tile validation helpers and prerequisites · 全瓦片验证工具及前置条件](../tooling/validation/README.md)
- [Release artifact checks · 发行包内容检查](../tooling/release/check_artifacts.py) · [Installed package smoke test · 安装包冒烟测试](../tooling/release/smoke_installed.py)

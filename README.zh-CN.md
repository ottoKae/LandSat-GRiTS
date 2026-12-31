<p align="center"><img src="assets/logo.svg" width="224" height="203" alt="LandSat-GRiTS"></p>
<p align="center">
  <strong>按固定格网构建 Landsat 时序数据立方体。</strong><br>
  <em>按日期和轨道查看同一地点的多年影像。</em>
</p>
<p align="center"><a href="README.md" lang="en">English</a> | <strong>简体中文</strong></p>
<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.12%E2%80%933.13-3776AB?logo=python&amp;logoColor=white" alt="Python 3.12–3.13"></a>
  <a href="#快速开始"><img src="https://img.shields.io/badge/CLI-landsat--grits-FE7402" alt="landsat-grits CLI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GRiTS%20NC%201.0-226476" alt="GRiTS 非商业软件许可 1.0"></a>
</p>
<p align="center">
  <a href="docs/SOURCES.md"><img src="https://img.shields.io/badge/Landsat-C2-042566" alt="Landsat Collection 2"></a>
  <a href="#mgrs-格网与-zarr-设计"><img src="https://img.shields.io/badge/MGRS-UTM-237C73" alt="MGRS / UTM"></a>
  <a href="#数据组织与波段"><img src="https://img.shields.io/badge/Zarr-v2-6B51A3" alt="Zarr v2"></a>
</p>
<p align="center"><a href="#landsat看深圳湾">深圳湾</a> · <a href="#快速开始">快速开始</a> · <a href="#下载与核验">下载</a> · <a href="#python-读取">读时序</a> · <a href="#文档">文档</a></p>

---

🛰️ **[LandSat-GRiTS](https://github.com/ottoKae/LandSat-GRiTS)** 是 [GRiTS Data Cubes](https://github.com/ottoKae/GRiTS_Data_Cubes_Agent/blob/main/README.zh-CN.md) 系列的 Landsat 逐景归档工具。USGS 的 Landsat 观测始于 1972 年。选择一块 MGRS 瓦片，将历年影像重投影到固定的 UTM 格网，按传感器和处理级别在本地建库。

🌍 从 Microsoft Planetary Computer 读取 MSS L1 和现代 L2 影像。现代 L1 可本地导入或选用[付费访问](#数据来源与费用)。<br>
📦 先查看场景清单，再逐景写入 Zarr。重跑同一清单会跳过已提交且来源指纹一致的场景。<br>
🔎 保留原始波段编号、质量标志、有效掩膜和来源，按场景、轨道或像元读取时序。<br>
💬 可用命令行操作，或让[智能体](#用自然语言下载)先查景数、保存清单。

## LandSat看深圳湾

深圳湾所在的 **49QHE** 瓦片，哪些年份能查到 Landsat 影像？Microsoft Planetary Computer 在线目录显示，**1973–2026 年每年都有记录**，共 **5,588 景**，分布在 **2,918 个 UTC 观测日**。

<p align="center">
  <a href="assets/shenzhen-bay-landsat.zh-CN.svg">
    <picture>
      <source media="(max-width: 600px)" srcset="assets/shenzhen-bay-landsat-mobile.zh-CN.svg">
      <img src="assets/shenzhen-bay-landsat.zh-CN.svg" alt="深圳湾同一窗口的 1973、2001、2010 和 2025 年假彩色影像。49QHE 在线目录在 1973–2026 年逐年有记录，含 MSS L1 205 景、TM L2 1,962 景、ETM+ L2 1,786 景和 OLI L2 1,635 景。" width="100%">
    </picture>
  </a>
</p>

**年份条统计整块瓦片**，亮格表示该年有至少一景影像与瓦片相交。把检索范围缩小到上图 15.36 km 见方的深圳湾窗口，可查到 **4,086 景**。相交的影像可能只覆盖部分区域，也可能有云。

四幅图中，红色多为植被。1973 年的 MSS 按数字量化值（DN）单独拉伸，三幅 L2 共用地表反射率色标。

<details>
<summary>查看在线检索范围、分产品统计和制图方法</summary>

通过 Microsoft Planetary Computer 的 [Landsat Collection 2 L1](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l1) 和 [L2](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2) 目录查询。按采集时间检索至 **2026-12-27 19:40 UTC**，2026 年为截至该时刻的结果。最早一景摄于 1973-10-31，最新一景摄于 2026-12-20。

| 产品 | 有记录的年份 | 景数 | 观测日 |
|---|---|---:|---:|
| MSS L1 | 1973–1985 | 205 | 172 |
| TM L2 | 1986–2011 | 1,962 | 998 |
| ETM+ L2 | 1999–2023 | 1,786 | 928 |
| OLI L2 | 2013–2026 | 1,635 | 834 |

同日不同景分别计数，观测日按 UTC 日期去重。不同传感器可在同一天过境，因此整块瓦片的观测日数需要跨产品去重。亮格只表示有记录，例如 1985 年有 1 景，2023 年有 250 景。

**只查目录。** 向 [STAC API](https://planetarycomputer.microsoft.com/api/stac/v1) 的 `/search` 提交 `POST` 查询，集合为 `landsat-c2-l1` 和 `landsat-c2-l2`，`datetime` 为 `1972-01-01T00:00:00Z/2026-12-27T19:40:00Z`。将 49QHE 的 WGS84 多边形传给 `intersects`。不设云量上限，跟随 `next` 读完各页，按集合名和条目 ID 去重。只读元数据即可统计，不需要下载影像。也可在[下载与核验](#下载与核验)中调整时段、卫星和产品配置，仅运行到 `plan`，该命令会写出场景清单。目录更新后结果可能变化。

**四幅示例影像。** 数据来自 [USGS Landsat Collection 2](docs/SOURCES.md)，经 Microsoft Planetary Computer 获取。下表列出四景的目录条目。`list_scenes` 返回的 `scene_id` 格式为 `集合名/条目 ID`。

| 产品 | STAC 条目 ID |
|---|---|
| `mss-l1` | `LM01_L1TP_131044_19731225_02_T2` |
| `etm-l2` | `LE07_L2SP_122044_20011120_02_T1` |
| `tm-l2` | `LT05_L2SP_122044_20101223_02_T1` |
| `oli-l2` | `LC09_L2SP_122044_20251208_02_T1` |

1. 用 `open_scene` 选择上表各景的 `optical` 组。窗口左上角为 EPSG:32649 的 (799980, 2500020) m，宽高均为 15.36 km。MSS 取 `window=(0, 0, 256, 256)`，其余三景取 `(0, 0, 512, 512)`。绘图前将空间轴从 `(x, y)` 转为 `(y, x)`。
2. 按 `nir08, red, green` 顺序映射到红、绿、蓝。三个波段的 `valid` 均为真才着色。四景均未另做云筛选。
3. MSS 直接使用 DN，三个通道分别取 13–112、28–90、40–75。L2 先按各景各波段的 `data * scale + offset` 计算反射率，三幅图统一取 0.008–0.400、0.016–0.260、0.022–0.230。每个通道归一化并截到 [0, 1] 后取 0.82 次幂。图像可用于辨认海岸形态，跨传感器定量分析还需处理光谱响应等差异。

</details>

<a name="独立安装与示例"></a>

## 快速开始

使用 Python 3.12 或 3.13，在仓库根目录安装。首次安装可能需要联网获取依赖，之后的两景示例可离线运行。请使用尚不存在的输出目录。

在 Windows 上，建议将仓库和输出目录放在较浅的路径。Zarr 写入时会生成更长的临时文件名。

```sh
python -m pip install .
python examples/offline_demo.py --output outputs/offline-demo
landsat-grits verify outputs/offline-demo/manifest.json
```

看到 `"manifest_satisfied": true` 和 `"missing_scenes": []` 即可继续。示例用 **64 × 64 像元的人工数据** 模拟 2025 年 1 月 1 日和 2 日的 L2 影像，`31NEA` 只是示例标识。

```sh
landsat-grits gui outputs/offline-demo/archive
```

打开 [本地浏览器界面](http://127.0.0.1:8765) 切换日期，按 `Ctrl+C` 停止服务。也可以直接[用 Python 读取两天的像元值](#python-读取)。如果使用 uv，用 `uv sync --locked` 安装，后续命令前加 `uv run`。

## Python 读取

完成离线示例后，读取两天中同一个像元的红光地表反射率。

```python
from landsat_grits.reader import list_scenes
from landsat_grits.storage import open_group

path = "outputs/offline-demo/archive/31NEA/oli-l2/30m.zarr"
for scene in list_scenes(path):
    print(scene["time"], scene["scene_id"])

with open_group(path, "optical") as ds:
    pixel = ds.sel(bands="red").isel(x=0, y=20)
    sr = pixel.data.where(pixel.valid) * pixel.scale + pixel.offset
    print(sr.compute().values)
```

两条场景记录的日期为 2025-01-01 和 2025-01-02。像元序列约为 `[NaN, 0.12175]`。第一天的像元无效，第二天先应用有效掩膜，再按该景的比例系数和偏移量换算。真实影像还需检查 QA。

<details>
<summary>已有 L1 归档时，读取 256 × 256 像元窗口</summary>

将示例路径替换为自己的 OLI L1 归档路径。

读取 L1 多光谱原始 DN，并只计算一个小窗口：

```python
from landsat_grits.storage import open_group

ds = open_group("outputs/archive/50RKV/oli-l1/30m.zarr", "optical")
try:
    print(ds.data.dims)  # ('time', 'bands', 'x', 'y')
    window = ds.isel(time=slice(0, 1), x=slice(0, 256), y=slice(0, 256))
    red_dn = window.data.sel(bands="red").where(
        window.valid.sel(bands="red")
    ).compute()
finally:
    ds.close()
```

读取 15 m 全色数据时，将 `open_group` 的组名 `"optical"` 改为 `"pan"`，并将两处 `bands="red"` 改为 `bands="pan"`。对于 L2 光学数据，先掩膜再按 `data * scale + offset` 转成地表反射率。

</details>

<details>
<summary>读取多个传感器的 L2 公共波段</summary>

`landsat_grits.reader.open_common_reflectance` 可从同格网的 `tm-l2`、`etm-l2`、`oli-l2` 读取六个公共反射率波段：`blue, green, red, nir08, swir16, swir22`，并应用有效性掩膜和比例系数。该接口仅接受 L2，**MSS L1 不进入公共 SR 视图**；它保留场景及轨道身份、检查格网一致性，不执行跨传感器光谱响应校正。建议指定 `track="WRS2/P122"`；已知多轨道默认拒绝，明确需要时设置 `allow_mixed_tracks=True`，仍逐景保留，不拼接像元。示例见[轨道读取说明](docs/OPTICAL_TRACKS.md)。

</details>

## 下载与核验

[深圳配置](examples/shenzhen_l2.yaml) 查询 **2025-12-17** 的 Landsat 9 `oli-l2`。这是单日下载示例。首图中的 OLI 影像摄于 **2025-12-08**。

先获取格网元数据，再联网检索目录，冻结场景清单。这两步不下载影像像元。

```sh
landsat-grits grid --tiles 49QHE --output data/mgrs.parquet
landsat-grits plan examples/shenzhen_l2.yaml --manifest outputs/shenzhen-plan.json
```

已有匹配的格网可跳过 `grid`。新计划请使用新文件名。检查清单中的 `scene_counts` 和 `estimated_uncompressed_array_bytes`。后者是未压缩数组容量估计，实际网络传输量和磁盘占用会有所不同。

确认范围后运行。程序按整块瓦片建库，输出到 `outputs/shenzhen-l2`。

```sh
landsat-grits run outputs/shenzhen-plan.json
landsat-grits verify outputs/shenzhen-plan.json
landsat-grits gui outputs/shenzhen-l2
```

中断后重跑同一条 `run`，已提交且来源一致的场景会被跳过。`verify` 核对冻结清单，请同时检查 `no_matching_catalog_scenes`。即使没有匹配场景，核验也可能通过。分析前还需按用途筛云并检查覆盖。

切换区域或时段时，请先准备对应的格网，复制 YAML 后修改 `mgrs_path`、`tiles`、日期和 `output`。配置里的路径相对 YAML，命令行的路径相对当前目录。[完整快速开始](docs/QUICKSTART.md) 包含虚拟环境、离线格网转换和 L1 本地导入。

## 用自然语言下载

在允许执行本机命令的 Codex 中打开已安装的仓库，可点名调用 [`$landsat-grits-download`](.agents/skills/landsat-grits-download/SKILL.md)。使用单数目录的工具可读取 [.agent 兼容入口](.agent/skills/landsat-grits-download/SKILL.md)。

> 查询深圳 49QHE 在 2025-12-17 有几景 Landsat 9 L2 影像。保存清单，报告预计数组大小，先不下载像元。

核对选择后，可以继续指示智能体使用上一步的清单。

> 将这份清单中的场景下载到配置指定的 `outputs/shenzhen-l2`，核验归档，报告缺失场景和未匹配的产品。

## 逐景归档

LandSat-GRiTS 支持 Landsat 1–5、7–9 的 MSS、TM、ETM+ 与 OLI/TIRS。Landsat 6 未进入轨道。默认归档 Level-1（L1），Level-2（L2）的地表反射率与可用地表温度分库存放。各组按 **`(time, bands, x, y)`** 排列，保留同日不同景。实际覆盖取决于所选区域、时段和上游产品。

- **读单景或单轨。** 用 `list_tracks`、`list_scenes` 定位观测，再用 `open_scene` 选择一景，或用 `open_track` 读取单轨序列。轨道由 WRS 系统和 Path 标识，Row 逐景保存。缺口保留原状。[光学轨道指南](docs/OPTICAL_TRACKS.md)
- **对比多景影像。** 分开处理 MSS 一级产品的数字量化值（DN）和二级产品的反射率。每次取样保留场景 ID、轨道、观测时间和有效掩膜。[旧版合成指南](docs/RESOLVER.md) 依赖含 `OpticalDailyResolver` 的 0.3.0 版本。公开的 GRiTS-Resolver 0.4 接口支持 Sentinel-1 和 Sentinel-2。

## L1 与 L2 的区别

L1、L2 表示处理级别，选择取决于需要保留哪些波段、分析什么物理量。

| 对比 | Level-1（L1） | Level-2（L2） |
|---|---|---|
| 处理与含义 | 已完成基础辐射和几何处理；交付为整数 DN，物理标定参数在 MTL 中 | 由 L1 生成大气校正后的地表反射率（SR）；条件满足时提供地表温度（ST） |
| 波段范围 | 保留相应传感器产品的全部光谱通道 | 不保留全部 L1 通道，例如全色、OLI 卷云和原生 TIRS B11 |
| 像元间距 | MSS 60 m；现代多光谱 30 m，全色 15 m | SR/ST 交付为 30 m；处理级别提高不意味着空间分辨率提高 |
| 适用任务 | 原生波段归档、自行标定或大气校正、全色及热红外研究 | 地表反射率时间序列、植被／土地覆盖和地表温度分析 |

L2 仍可能包含云、云影和无效像元，需结合 QA 筛选；本仓库不会自动去云。MSS 没有官方 Collection 2 L2 产品，保留为 `mss-l1`。产品定义见 [USGS L1 说明](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-1-data)、[L2 说明](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products)和 [MSS L2 范围说明](https://www.usgs.gov/faqs/how-do-landsat-collection-2-level-2-products-compare-products-collection-1)。

## 数据来源与费用

程序先通过 STAC 目录检索场景，再读取目录指向的影像文件。目录检索和影像读取是两个步骤。

| 产品 | 检索与数据来源 | Collection | 当前读取方式 |
|---|---|---|---|
| `mss-l1` | [Microsoft Planetary Computer（PC）](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l1) | `landsat-c2-l1` | 获取临时访问签名，在线读取公开 COG |
| `tm-l1`、`etm-l1`、`oli-l1` | [USGS STAC](https://landsatlook.usgs.gov/stac-server) | `landsat-c2l1` | 导入本地已下载产品，或配置 AWS Requester Pays 在线读取 |
| `tm-l2`、`etm-l2`、`oli-l2` | [Microsoft Planetary Computer（PC）](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2) | `landsat-c2-l2` | 获取临时访问签名，在线读取公开 COG |

**L1 和 L2 数据本身都免费。** USGS EarthExplorer 仍提供免费下载；AWS Requester Pays 是另一种云端访问方式，由请求方的 AWS 账户承担请求和适用的数据传输费用，费用取决于请求次数、传输量和访问位置，不按像元单独出售影像。参见 [USGS 费用说明](https://www.usgs.gov/faqs/when-do-i-need-amazon-web-services-aws-account-access-landsat-data-cloud-there-a-cost)和 [AWS 计费机制](https://docs.aws.amazon.com/AmazonS3/latest/userguide/RequesterPaysBuckets.html)。

本仓库的 PC 路线无需配置 AWS 账户。现代 L1 可以先从 EarthExplorer 下载，再用本地模式导入；**仓库尚未实现 EarthExplorer 登录或 M2M 自动下载**。只有显式设置 `access.mode: aws-requester-pays` 才会启用该云端计费访问；默认 `auto` 不启用。

## 从 TIFF 到 Zarr 的流程

**源影像是 GeoTIFF／COG，归档结果是 Zarr。** COG 是适合远程按块读取的 GeoTIFF。在线模式按窗口读取源文件，在内存中重投影后直接写入 Zarr，无需先把完整景下载到本地，也不生成中间 TIFF。

```text
MGRS extent → 固定 UTM 格网 → STAC 检索 → 冻结场景清单
                                               ↓
在线模式：远端 COG ──按窗口读取──┐
                              ├→ 内存中重投影 → 写入 Zarr 块 → 完成一景后提交
本地模式：已下载、解包的 TIFF ──┘
```

两条路线使用相同的重投影和写入流程。本地模式需要事先准备 TIFF 和 MTL 元数据；程序读取后保留源文件。在线读取仍会传输源数据块和元数据，传输量不等于目标 Zarr 的大小。

## 数据组织与波段

归档层级为 **`MGRS tile / 传感器与产品级别 / Zarr / 变量组`**。按传感器族分库可保留独有波段，按级别分库可区分 L1 DN 与 L2 地表物理量，避免把含义不同的数值放入同一时间序列。

- 同一传感器族、同一产品级别的不同卫星进入同一个时间序列，通过 `platform(time)` 保留卫星身份。例如，Landsat 4/5 的 TM Level-1 共用 `tm-l1`，其 MSS 观测进入 `mss-l1`。
- Level-1 与 Level-2 分开保存。L1 的原始数字量化值（DN）、L2 地表反射率和 L2 地表温度具有不同含义。
- 每个产品内部按 `optical`、`thermal`、`pan`、`ancillary`、`qa` 分组，各组保留对应的数据类型和交付像元间距。
- `bands` 使用 `red`、`nir08` 等语义名称，同时通过 `source_band(time,bands)` 保留原始波段编号。相同语义名称不意味着不同传感器的光谱响应相同。

<details>
<summary>查看 MSS、TM、ETM+ 与 OLI/TIRS 的 L1 波段表</summary>

### Level-1：默认的原生波段档案

默认配置见 [config/example.yaml](config/example.yaml)。下表的波段数量不含 QA。

| 产品键 | Landsat 卫星 | 传感器 | 多光谱组 `optical` | 热红外组 `thermal` | 全色组 `pan` | 光谱通道总数 |
|---|---|---|---|---|---|---:|
| `mss-l1` | 1–5 | MSS | 4 个，60 m | — | — | 4 |
| `tm-l1` | 4、5 | TM | 6 个，30 m | B6，30 m | — | 7 |
| `etm-l1` | 7 | ETM+ | 6 个，30 m | B6_VCID_1、B6_VCID_2，30 m | B8，15 m | 9 |
| `oli-l1` | 8、9 | OLI/TIRS；含 OLI-2/TIRS-2 | 8 个，30 m | B10、B11，30 m | B8，15 m | 11 |

ETM+ 的 8 个命名波段因 B6 包含两个增益，保存为 9 个数据通道。OLI/TIRS 的 11 个波段包含全色、卷云和两个热红外波段；OLI-only 或 TIRS-only 场景按实际采集情况保存，其余位置记录为 `present=false`。应有波段缺失则报错。

以下为 **L1 光谱波段原始编号与 Zarr 波段名称的完整对应表**；“—”表示该传感器没有对应通道。

| Zarr 组 | `bands` 名称 | 含义 | MSS：卫星 1–3 | MSS：卫星 4–5 | TM：卫星 4–5 | ETM+：卫星 7 | OLI/TIRS：卫星 8–9 |
|---|---|---|---|---|---|---|---|
| `optical` | `coastal` | 海岸／气溶胶 | — | — | — | — | B1 |
| `optical` | `blue` | 蓝光 | — | — | B1 | B1 | B2 |
| `optical` | `green` | 绿光 | B4 | B1 | B2 | B2 | B3 |
| `optical` | `red` | 红光 | B5 | B2 | B3 | B3 | B4 |
| `optical` | `nir08` | 近红外；MSS 为第一个近红外通道 | B6 | B3 | B4 | B4 | B5 |
| `optical` | `nir09` | MSS 第二个近红外通道 | B7 | B4 | — | — | — |
| `optical` | `swir16` | 短波红外 1 | — | — | B5 | B5 | B6 |
| `optical` | `swir22` | 短波红外 2 | — | — | B7 | B7 | B7 |
| `optical` | `cirrus` | 卷云 | — | — | — | — | B9 |
| `thermal` | `lwir` | TM 热红外／ETM+ 低增益热红外 | — | — | B6 | B6_VCID_1 | — |
| `thermal` | `lwir_high` | ETM+ 高增益热红外 | — | — | — | B6_VCID_2 | — |
| `thermal` | `lwir11` | TIRS 热红外 1 | — | — | — | — | B10 |
| `thermal` | `lwir12` | TIRS 热红外 2 | — | — | — | — | B11 |
| `pan` | `pan` | 全色 | — | — | — | B8 | B8 |

这里的分辨率指 **Collection 2 交付产品的像元间距**：MSS 为 60 m；热红外产品交付为 30 m，而 TM、ETM+、TIRS 的原始热探测器分辨率分别为 120、60、100 m。全色组保持 15 m，并在 MGRS extent 上独立建格网。

</details>

<details>
<summary>查看 L2 反射率、温度与辅助波段</summary>

### Level-2：独立的地表反射率与温度档案

可选配置见 [config/example_l2.yaml](config/example_l2.yaml)。MSS 没有官方 Collection 2 Level-2 产品，该配置仍以 `mss-l1` 保存早期 MSS。下列 L2 产品的各组像元间距均为 30 m。

| 产品键 | Landsat／传感器 | `optical`：名称 → 原始编号 | `thermal`：名称 → 原始编号 | `ancillary` | `qa` |
|---|---|---|---|---|---|
| `tm-l2` | 4、5／TM | blue → SR_B1；green → SR_B2；red → SR_B3；nir08 → SR_B4；swir16 → SR_B5；swir22 → SR_B7 | surface_temperature → ST_B6 | 8 个 ST 辅助变量＋SR_ATMOS_OPACITY | QA_PIXEL、QA_RADSAT、SR_CLOUD_QA |
| `etm-l2` | 7／ETM+ | blue → SR_B1；green → SR_B2；red → SR_B3；nir08 → SR_B4；swir16 → SR_B5；swir22 → SR_B7 | surface_temperature → ST_B6 | 8 个 ST 辅助变量＋SR_ATMOS_OPACITY | QA_PIXEL、QA_RADSAT、SR_CLOUD_QA |
| `oli-l2` | 8、9／OLI-TIRS | coastal → SR_B1；blue → SR_B2；green → SR_B3；red → SR_B4；nir08 → SR_B5；swir16 → SR_B6；swir22 → SR_B7 | surface_temperature → ST_B10 | 8 个 ST 辅助变量 | QA_PIXEL、QA_RADSAT、SR_QA_AEROSOL |

8 个 ST 辅助变量为 `ST_QA`、`ST_TRAD`、`ST_URAD`、`ST_DRAD`、`ST_ATRAN`、`ST_EMIS`、`ST_EMSD`、`ST_CDIST`。其中 **ST_QA 是连续的温度不确定度**，归入 `ancillary`；位编码质量标志归入 `qa`。全部 L1 产品也保存 QA_PIXEL 和 QA_RADSAT。

L2 不提供 L1 的全色、卷云和原生 B11 通道，因此与 L1 独立归档。只有反射率的 L2SR 场景仍会保留；缺少的温度与辅助变量以填充值和 `present=false` 表示。完整变量名称、单位和比例系数以[波段注册表](src/landsat_grits/bands.py)为准，也可运行 `landsat-grits bands` 查看。

</details>

<details>
<summary>查看数值换算与质量标志</summary>

### 数值与质量标志

| 变量组 | 存储内容与类型 | 读取解释 |
|---|---|---|
| `optical` | L1 MSS/TM/ETM+ 为 `uint8`；L1 OLI 和 L2 为 `uint16` | L1 保留 DN；L2 地表反射率为 `DN × 0.0000275 - 0.2` |
| `thermal` | L1 TM/ETM+ 为 `uint8`；L1 TIRS 和 L2 为 `uint16` | L1 保留 DN；L2 地表温度为 `DN × 0.00341802 + 149` K |
| `pan` | ETM+ 为 `uint8`；OLI 为 `uint16` | L1 原始 DN，15 m |
| `ancillary` | L2 连续辅助变量，`int16` | 逐波段应用 `scale/offset`，填充值为 `-9999` |
| `qa` | 质量位编码，统一存为 `uint16` | 保留原始位值和 `source_dtype`；按传感器对应位定义解释 |

L1、L2 均保留源产品的整数值，写入时不转换成浮点物理量。`open_group` 返回这些整数及解释字段；读取 L2 时先应用 `valid` 掩膜，再用 `data × scale + offset` 转换。**`valid` 表示像元有效性，不等于无云或高质量。** QA_RADSAT 的 0 是有效值。L1 光谱波段的 `scale=1, offset=0, unit=DN` 只表示保留 DN，不能据此得到反射率或温度；物理标定系数保存在原始 MTL 中。

各变量的有效范围可能不同。影像覆盖应以测量波段的 `valid` 判断，质量波段的有效 0 不能单独作为有影像或无云的依据。

</details>

## MGRS 格网与 Zarr 设计

示例使用本仓库 `data/mgrs.parquet`，可通过 `landsat-grits grid` 从官方格网生成，也可提供自己的 GeoParquet。每个 tile 的 WGS84 多边形先投影到对应 UTM，取外包矩形，再按目标像元间距向外对齐；格网在影像检索前确定，不随场景或年份变化。输出覆盖这个矩形，不按多边形边缘再次裁切。清单保存格网参数与源表 SHA-256。

格网命令只写入指定的瓦片，拒绝缺失瓦片、无效几何和跨日期变更线几何。也可使用自己的 GeoParquet。不同分辨率分别对齐，同一 extent 的 15 m 数组尺寸不能简单由 30 m 尺寸乘二得到。

```text
<output>/
└── <MGRS tile>/
    ├── mss-l1/60m.zarr/    → optical, qa
    ├── tm-l1/30m.zarr/     → optical, thermal, qa
    ├── etm-l1/30m.zarr/    → optical, thermal, pan, qa
    ├── oli-l1/30m.zarr/    → optical, thermal, pan, qa
    ├── tm-l2/30m.zarr/     → optical, thermal, ancillary, qa
    ├── etm-l2/30m.zarr/    → optical, thermal, ancillary, qa
    └── oli-l2/30m.zarr/    → optical, thermal, ancillary, qa
```

每个 `.zarr` 是包含数组、元数据和压缩块的目录。只生成配置中选定且有场景的产品。路径中的 `30m.zarr` 表示主格网；其中 `pan` 使用独立的 15 m 坐标，各组共享场景时间与身份。

| 数组／坐标 | 维度 | 用途 |
|---|---|---|
| `data`、`valid` | `(time, bands, x, y)` | 原始数据与像元有效掩膜 |
| `present` | `(time, bands)` | 区分整个波段缺失与局部像元无效 |
| `scale`、`offset`、`source_band`、`source_dtype` | `(time, bands)` | 数值解释与原始波段信息 |
| `time`、`scene_id`、`platform` | `(time)` | UTC 观测时间、来源场景、卫星身份 |
| `bands`、`x`、`y` | 各自的一维坐标 | 波段名称与投影坐标中的像元中心 |
| `spatial_ref` | 标量 | CRS 信息 |

`x` 向东递增，`y` 向南递减；写入前将常规栅格的 `(y,x)` 转置为 `(x,y)`。空间重投影采用最近邻，保留源像元的 DN 和 QA 位值。`time` 记录每景实际的 UTC 观测时间；同一时刻的不同场景分别保留，不自动拼成一景或合成为月数据。

<details>
<summary>查看分块、逐景提交、恢复与来源记录</summary>

### 分块与压缩

- 使用 **Zarr 格式 2**，压缩方式为 Blosc/Zstd，级别 5。
- `data/valid` 默认 chunks 为 **`(1,1,512,512)`**：每块保存一景、一个波段、一个空间窗口。小于 512 像元的格网按实际尺寸分块。
- 时间块长度为 1，新增场景不需要重写已提交的历史像元块；单波段分块便于按需读取。
- 不同分辨率和变量类型分组保存，避免把 15 m 全色降为 30 m，或把 QA 与反射率混成同一数组。

这种设计适合逐景追加和空间窗口读取。长期、多波段归档会产生较多小文件，跨大量日期读取小区域也需访问多个块。`plan` 提供未压缩数组字节数和 `data/valid` 块数量上限，便于预估规模；它们不代表实际磁盘占用或网络下载量。

### 提交、续传与来源记录

每个产品库旁保存以下文件：

```text
30m.zarr/                  # 分组数组
30m.zarr.commits.json       # 已完成的场景及来源指纹
30m.zarr.provenance/        # 逐景 STAC、MTL 和源栅格信息
30m.zarr.lock               # 单写入者锁
```

一景的各组数据写完并通过检查后，才更新提交记录。再次运行同一清单会跳过已提交且来源指纹一致的场景；失败场景清理未提交的尾部后重新写入，**续传粒度为场景**。提交记录或数组结构异常时停止处理，详细恢复边界见[存储设计](docs/DESIGN.md)。

归档按观测时间和场景标识顺序追加，不支持插入到已归档历史中。读取期间应停止向同一个库写入。长期保存或迁移时，应一并保留 Zarr、提交记录、来源目录及冻结清单。

### 已落实的读写优化

- 每个波段复用数组句柄，每组集中写入波段元数据，减少重复访问。
- 目录请求支持分页和有界重试；PC 临时签名按有效期复用，持久化来源记录时移除访问凭据。
- 本地源目录每个作业只建立一次文件索引；读取前后和场景提交前检查源文件状态。
- 写入前检查格网、波段、类型、分块和提交记录，防止不兼容数据追加到已有库。

</details>

## 文档

[快速开始](docs/QUICKSTART.md) · [浏览归档](docs/GUI.md) · [轨道与场景](docs/OPTICAL_TRACKS.md) · [数据来源](docs/SOURCES.md) · [中英文文档索引](docs/README.md)

此前发布的测试版 [v0.2.0b1](https://github.com/ottoKae/LandSat-GRiTS/releases/tag/v0.2.0b1) 仍适用原 MIT 许可。可查看 [Windows 与 Linux 的 CI 配置](.github/workflows/ci.yml)及[运行记录](https://github.com/ottoKae/LandSat-GRiTS/actions/workflows/ci.yml)。

## 许可与开发

**[GRiTS 非商业软件许可 1.0](LICENSE)**　自有代码从本版（`0.2.0b2`）起免费用于非商业科研、教学和个人项目。**禁止商用及有偿交付**，包括高校承接的有偿委托项目、企业内部商业运营和收费 API。旧版及第三方材料保留原有条款。

卫星产品及外部格网遵循各自来源条件，见 [NOTICE](NOTICE.md)。
[贡献与测试](CONTRIBUTING.md) · [发布流程](docs/RELEASE.md) · [v0.2.0b1 版本说明](docs/RELEASE_NOTES_v0.2.0b1.md) · [变更记录](CHANGELOG.md)。

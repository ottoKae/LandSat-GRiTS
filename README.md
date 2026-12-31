<p align="center"><img src="assets/logo.svg" width="224" height="203" alt="LandSat-GRiTS"></p>
<p align="center">
  <strong>Build a local Landsat cube on a fixed grid.</strong><br>
  <em>Explore decades of imagery by date and track.</em>
</p>
<p align="center"><strong>English</strong> | <a href="README.zh-CN.md" lang="zh-CN">简体中文</a></p>
<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.12%E2%80%933.13-3776AB?logo=python&amp;logoColor=white" alt="Python 3.12–3.13"></a>
  <a href="#quick-start"><img src="https://img.shields.io/badge/CLI-landsat--grits-FE7402" alt="landsat-grits CLI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GRiTS%20NC%201.0-226476" alt="GRiTS Noncommercial Software License 1.0"></a>
</p>
<p align="center">
  <a href="docs/SOURCES.md"><img src="https://img.shields.io/badge/Landsat-C2-042566" alt="Landsat Collection 2"></a>
  <a href="#mgrs-grids-and-zarr-design"><img src="https://img.shields.io/badge/MGRS-UTM-237C73" alt="MGRS / UTM"></a>
  <a href="#archive-layout-and-bands"><img src="https://img.shields.io/badge/Zarr-v2-6B51A3" alt="Zarr v2"></a>
</p>
<p align="center"><a href="#shenzhen-bay-through-landsat">Shenzhen</a> · <a href="#quick-start">Start</a> · <a href="#download-and-verify">Download</a> · <a href="#reading-with-python">Read</a> · <a href="#documentation">Docs</a></p>

---

🛰️ **[LandSat-GRiTS](https://github.com/ottoKae/LandSat-GRiTS)** archives individual Landsat scenes for the [GRiTS Data Cubes](https://github.com/ottoKae/GRiTS_Data_Cubes_Agent) series. The USGS Landsat record begins in 1972. Choose an MGRS tile to reproject scenes onto a fixed UTM grid. The local cube groups observations by sensor family and processing level.

🌍 Read MSS L1 and modern L2 from Microsoft Planetary Computer. Import modern L1 locally or opt into [paid access](#data-sources-and-costs).<br>
📦 Review the scene list first. Rerun a manifest to skip scenes with matching fingerprints already in Zarr.<br>
🔎 Keep original band numbers, quality flags, validity masks and provenance. Read by scene, track or pixel.<br>
💬 Use the CLI or ask an [agent](#download-with-an-agent) to count scenes and save a manifest.

## Shenzhen Bay through LandSat

Which years have Landsat imagery for tile **49QHE**, which includes Shenzhen Bay? The Microsoft Planetary Computer catalogue lists scenes for **every year from 1973 through 2026**. The **5,588 scenes** fall on **2,918 distinct UTC dates**.

<p align="center">
  <a href="assets/shenzhen-bay-landsat.svg">
    <picture>
      <source media="(max-width: 600px)" srcset="assets/shenzhen-bay-landsat-mobile.svg">
      <img src="assets/shenzhen-bay-landsat.svg" alt="Four views of Shenzhen Bay in 1973, 2001, 2010 and 2025. The catalogue lists scenes for tile 49QHE in every year from 1973 through 2026, with 205 MSS L1, 1,962 TM L2, 1,786 ETM+ L2 and 1,635 OLI L2 scenes." width="100%">
    </picture>
  </a>
</p>

**The year grid covers the whole tile.** A bright cell marks a year with at least one intersecting scene for that product. Narrowing the search to the 15.36 km square shown above gives **4,086 scenes**. Some scenes cover only part of the area or contain clouds.

Vegetation generally appears red. The 1973 MSS image uses its own digital number (DN) stretch. The three L2 views share a surface reflectance scale.

<details>
<summary>Catalogue search, counts by product and display settings</summary>

The search used the Microsoft Planetary Computer [Landsat Collection 2 L1](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l1) and [L2](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2) catalogues. Counts use acquisition dates through **2026-12-27 19:40 UTC**. The earliest match was 1973-10-31 and the latest was 2026-12-20. The 2026 count covers only the period up to the cutoff.

| Product | Years with scenes | Scenes | UTC dates |
|---|---|---:|---:|
| MSS L1 | 1973–1985 | 205 | 172 |
| TM L2 | 1986–2011 | 1,962 | 998 |
| ETM+ L2 | 1999–2023 | 1,786 | 928 |
| OLI L2 | 2013–2026 | 1,635 | 834 |

Count distinct scenes separately even when they share a date. Count each UTC date once across all four products because different sensors can observe the tile on the same day. Each bright cell indicates presence. For example, 1985 has one scene and 2023 has 250.

**Search the catalogue only.** Send a `POST` request to `/search` on the [STAC API](https://planetarycomputer.microsoft.com/api/stac/v1) for collections `landsat-c2-l1` and `landsat-c2-l2`. Set `datetime` to `1972-01-01T00:00:00Z/2026-12-27T19:40:00Z` and use the WGS84 polygon of 49QHE for `intersects`. Leave cloud cover unfiltered, follow all `next` links and deduplicate by collection and item ID. This requires metadata only. You can also change the dates, missions and products in [Download and verify](#download-and-verify) and stop after `plan`, which writes a scene manifest. Counts may change as the catalogue is updated.

**The four image panels** use [USGS Landsat Collection 2](docs/SOURCES.md) data accessed via Microsoft Planetary Computer. In the `scene_id` returned by `list_scenes`, the collection name and a slash precede each item ID below.

| Product | STAC item ID |
|---|---|
| `mss-l1` | `LM01_L1TP_131044_19731225_02_T2` |
| `etm-l2` | `LE07_L2SP_122044_20011120_02_T1` |
| `tm-l2` | `LT05_L2SP_122044_20101223_02_T1` |
| `oli-l2` | `LC09_L2SP_122044_20251208_02_T1` |

1. Select the `optical` group of each scene with `open_scene`. The window starts at the upper-left corner (799980, 2500020) m in EPSG:32649 and measures 15.36 km on each side. Use `window=(0, 0, 256, 256)` for MSS and `(0, 0, 512, 512)` for the other three scenes. Transpose the spatial axes from `(x, y)` to `(y, x)` for display.
2. Map `nir08, red, green` to RGB. Display only pixels where all three bands have `valid=True`. The four panels use no additional cloud filter.
3. Stretch MSS DN over 13–112, 28–90 and 40–75 for the three channels. For L2, compute reflectance with each scene's per-band `data * scale + offset`. Use 0.008–0.400, 0.016–0.260 and 0.022–0.230 for all three L2 views. Normalise each channel, clip to [0, 1] and raise to the power 0.82. Use these images to inspect coastal features. Quantitative comparisons across sensors require additional checks, including spectral response.

</details>

<a name="standalone-installation-and-examples"></a>

## Quick start

Use Python 3.12 or 3.13 from the repository root. Installing dependencies may require a network connection. The two-scene example runs offline after installation. Choose an output directory that does not yet exist.

On Windows, keep the checkout and output paths short. Zarr adds longer temporary filenames during writes.

```sh
python -m pip install .
python examples/offline_demo.py --output outputs/offline-demo
landsat-grits verify outputs/offline-demo/manifest.json
```

Look for `"manifest_satisfied": true` and `"missing_scenes": []`. The demo uses **synthetic 64 × 64 pixel arrays** for 1 and 2 January 2025. The tile ID `31NEA` labels the test window.

```sh
landsat-grits gui outputs/offline-demo/archive
```

Switch dates in the [local viewer](http://127.0.0.1:8765) and press `Ctrl+C` to stop the server. You can also [read the two values in Python](#reading-with-python). With uv, install with `uv sync --locked` and prefix subsequent commands with `uv run`.

## Reading with Python

After the offline demo, read red surface reflectance at the same pixel on both dates.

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

The two records are dated 2025-01-01 and 2025-01-02. Expect approximately `[NaN, 0.12175]`. The first pixel is invalid. For the second, the code applies the validity mask and the scene’s scale and offset. Check QA as well when using real imagery.

<details>
<summary>Read a 256 × 256 pixel window from an existing L1 archive</summary>

Replace the sample path with your own OLI L1 store.

Read raw L1 multispectral DN and compute only a small window.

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

To read 15 m panchromatic data, change the group name in `open_group` from `"optical"` to `"pan"` and change both occurrences of `bands="red"` to `bands="pan"`. For L2 optical data, apply the mask first, then convert to surface reflectance with `data * scale + offset`.

</details>

<details>
<summary>Read common L2 bands across sensors</summary>

`landsat_grits.reader.open_common_reflectance` reads six shared reflectance bands from `tm-l2`, `etm-l2`, and `oli-l2` stores on the same grid. These bands are `blue, green, red, nir08, swir16, swir22`. The reader applies the validity mask and scale factors. It accepts L2 products only, so **MSS L1 is excluded from the common SR view**. It preserves scene and track identity, checks grid consistency, and does not correct for differences in sensor spectral response. Specify a track such as `track="WRS2/P122"`. By default, the reader rejects input containing multiple known tracks. Set `allow_mixed_tracks=True` to read them together while keeping each scene separate, without mosaicking pixels. [Track reading examples](docs/OPTICAL_TRACKS.md)

</details>

## Download and verify

The [Shenzhen configuration](examples/shenzhen_l2.yaml) selects Landsat 9 `oli-l2` on **2025-12-17**. This example downloads one day. The OLI panel above shows **2025-12-08**.

First fetch the grid metadata and search the catalogue online. This freezes the scene list without transferring image pixels.

```sh
landsat-grits grid --tiles 49QHE --output data/mgrs.parquet
landsat-grits plan examples/shenzhen_l2.yaml --manifest outputs/shenzhen-plan.json
```

Skip `grid` if you already have the matching grid. Use a new filename for each new plan. Inspect `scene_counts` and `estimated_uncompressed_array_bytes` in the manifest. The latter estimates uncompressed array size. Network transfers and disk usage will differ.

After checking the selection, build the full tile in `outputs/shenzhen-l2`.

```sh
landsat-grits run outputs/shenzhen-plan.json
landsat-grits verify outputs/shenzhen-plan.json
landsat-grits gui outputs/shenzhen-l2
```

After an interruption, repeat the same `run` command. It skips committed scenes with matching fingerprints. `verify` checks the frozen selection. Inspect `no_matching_catalog_scenes` too, since an empty selection can pass verification. Check cloud flags and spatial coverage before analysis.

For another area or period, prepare the grid, copy the YAML file and change `mgrs_path`, `tiles`, the dates and `output`. Paths in the YAML resolve relative to that file. CLI paths resolve relative to your working directory. The [full quickstart](docs/QUICKSTART.md) covers virtual environments, offline grid conversion and local L1 imports.

## Download with an agent

Open the checkout in Codex with the CLI installed and local command execution enabled. You can invoke [`$landsat-grits-download`](.agents/skills/landsat-grits-download/SKILL.md) directly. Tools using the singular directory can use the [.agent entry](.agent/skills/landsat-grits-download/SKILL.md).

> Count the Landsat 9 L2 scenes for Shenzhen tile 49QHE on 2025-12-17. Save the manifest, report the estimated array size and stop before downloading pixels.

After checking the selection, ask the agent to reuse the manifest.

> Download the scenes in that manifest to the configured `outputs/shenzhen-l2` directory. Verify the archive and report any missing scenes or products with no matches.

## Scene archives

LandSat-GRiTS supports MSS, TM, ETM+ and OLI/TIRS on Landsat 1–5 and 7–9. Landsat 6 did not reach orbit. The default is Level-1 (L1). Separate Level-2 (L2) stores hold surface reflectance and surface temperature where available. Groups use **`(time, bands, x, y)`** and keep scenes from the same day separate. Coverage depends on the location, period and upstream products.

- **Read one scene or track.** Locate observations with `list_tracks` and `list_scenes`, then select a scene with `open_scene` or read a series with `open_track`. The WRS system and path identify a track. Each scene retains its row. Gaps stay unfilled. [Optical track guide](docs/OPTICAL_TRACKS.md)
- **Compare scenes.** Keep MSS Level-1 digital numbers separate from Level-2 reflectance. Retain the scene ID, track, acquisition time and valid mask for every sample. The [legacy compositing guide](docs/RESOLVER.md) requires a separate 0.3.0 build with `OpticalDailyResolver`. The public GRiTS-Resolver 0.4 API covers Sentinel-1 and Sentinel-2.

## Choosing between L1 and L2

L1 and L2 are processing levels. Choose the level according to the bands you need to preserve and the physical quantity you intend to analyze.

| Property | Level-1 (L1) | Level-2 (L2) |
|---|---|---|
| Processing and meaning | Basic radiometric and geometric processing. Values are delivered as integer DN, with calibration parameters in the MTL metadata. | Atmospherically corrected surface reflectance (SR) derived from L1. Surface temperature (ST) is available when processing conditions allow. |
| Band coverage | All spectral channels in the corresponding sensor product. | A subset of the L1 channels. Panchromatic, OLI cirrus, and native TIRS B11 are absent. |
| Pixel spacing | MSS at 60 m, modern multispectral products at 30 m, and panchromatic at 15 m. | SR and ST are delivered at 30 m. A higher processing level does not imply finer spatial resolution. |
| Typical uses | Native-band archiving, custom calibration or atmospheric correction, panchromatic and thermal infrared studies. | Surface reflectance time series, vegetation and land-cover analysis, and surface temperature analysis. |

L2 may still contain cloud, cloud shadow, and invalid pixels. Apply the appropriate QA filters when reading the data. The archive does not automatically remove clouds. MSS has no official Collection 2 L2 product and is archived as `mss-l1`. [USGS Level-1 data](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-1-data) · [USGS Level-2 science products](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products) · [USGS explanation of MSS Level-2 coverage](https://www.usgs.gov/faqs/how-do-landsat-collection-2-level-2-products-compare-products-collection-1)

## Data sources and costs

The software first discovers scenes through a STAC catalog, then reads the imagery files referenced by that catalog.

| Product | Catalog and data source | Collection | Image access |
|---|---|---|---|
| `mss-l1` | [Microsoft Planetary Computer (PC)](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l1) | `landsat-c2-l1` | Read public cloud-optimized GeoTIFFs (COGs) online using temporary access signatures. |
| `tm-l1`, `etm-l1`, `oli-l1` | [USGS STAC](https://landsatlook.usgs.gov/stac-server) | `landsat-c2l1` | Import previously downloaded products, or configure AWS Requester Pays for online access. |
| `tm-l2`, `etm-l2`, `oli-l2` | [Microsoft Planetary Computer (PC)](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2) | `landsat-c2-l2` | Read public COGs online using temporary access signatures. |

**L1 and L2 imagery is free.** USGS EarthExplorer offers free downloads. AWS Requester Pays is a separate cloud access option. The requester's AWS account pays request charges and applicable data-transfer charges. The cost depends on the number of requests, the volume transferred, and the access location. There is no per-pixel imagery fee. [USGS cost guidance](https://www.usgs.gov/faqs/when-do-i-need-amazon-web-services-aws-account-access-landsat-data-cloud-there-a-cost) · [AWS Requester Pays billing](https://docs.aws.amazon.com/AmazonS3/latest/userguide/RequesterPaysBuckets.html)

Planetary Computer access requires no AWS account. For modern L1 products, you can download the source files from EarthExplorer and import them in local mode. **The software does not implement EarthExplorer login or automated M2M downloads.** Billable AWS access requires an explicit `access.mode: aws-requester-pays` setting. It is disabled in the default `auto` mode.

## From TIFF to Zarr

**GeoTIFF or COG files are the source, and Zarr is the archive format.** A COG is a GeoTIFF organized for remote block reads. In online mode, the software reads windows from each source, reprojects them in memory, and writes them directly to Zarr. This avoids downloading a full scene first or creating intermediate TIFF files.

```text
MGRS extent → fixed UTM grid → STAC search → frozen scene manifest
                                                    ↓
Online: remote COGs read by window ────┐
                                      ├→ reproject in memory → write Zarr chunks → commit scene
Local: downloaded and unpacked TIFFs ──┘
```

Both modes use the same reprojection and writing steps. Local mode requires TIFF files and MTL metadata in advance and preserves those source files. Online mode transfers source blocks and metadata. The transfer volume can differ from the size of the resulting Zarr archive.

## Archive layout and bands

The archive hierarchy is **`MGRS tile / sensor family and product level / Zarr store / variable group`**. Separate sensor stores preserve sensor-specific bands, and separate product levels keep L1 DN and L2 surface quantities in their own time series.

- Satellites with the same sensor family and product level share a time series. The `platform(time)` coordinate identifies each satellite. For example, Landsat 4 and 5 TM Level-1 scenes share `tm-l1`, while their MSS observations go into `mss-l1`.
- L1 and L2 are stored separately. L1 DN, L2 surface reflectance, and L2 surface temperature represent different quantities.
- Within a product, the `optical`, `thermal`, `pan`, `ancillary`, and `qa` groups retain the corresponding data types and delivered pixel spacings.
- The `bands` coordinate uses names such as `red` and `nir08`. The `source_band(time,bands)` field preserves the original band identifier. Spectral response can vary across sensors even when a band shares the same name.

<details>
<summary>View L1 bands for MSS, TM, ETM+ and OLI/TIRS</summary>

### Level-1 native-band archive

L1 is the default. The band counts below exclude QA. [Default configuration](config/example.yaml)

| Product key | Landsat satellites | Sensor | Multispectral `optical` | Thermal infrared `thermal` | Panchromatic `pan` | Spectral channels |
|---|---|---|---|---|---|---:|
| `mss-l1` | 1–5 | MSS | 4 at 60 m | — | — | 4 |
| `tm-l1` | 4, 5 | TM | 6 at 30 m | B6 at 30 m | — | 7 |
| `etm-l1` | 7 | ETM+ | 6 at 30 m | B6_VCID_1 and B6_VCID_2 at 30 m | B8 at 15 m | 9 |
| `oli-l1` | 8, 9 | OLI/TIRS, including OLI-2/TIRS-2 | 8 at 30 m | B10 and B11 at 30 m | B8 at 15 m | 11 |

ETM+ has 8 named bands and two gain channels for B6, giving 9 stored channels. The 11 OLI/TIRS bands include panchromatic, cirrus, and two thermal infrared bands. OLI-only or TIRS-only scenes retain the channels actually acquired. Other channels have `present=false`. A missing band that should have been acquired raises an error.

The table maps every native L1 spectral band to its Zarr band name. A dash indicates that the sensor has no corresponding channel.

| Zarr group | `bands` name | Meaning | MSS, Landsat 1–3 | MSS, Landsat 4–5 | TM, Landsat 4–5 | ETM+, Landsat 7 | OLI/TIRS, Landsat 8–9 |
|---|---|---|---|---|---|---|---|
| `optical` | `coastal` | Coastal/aerosol | — | — | — | — | B1 |
| `optical` | `blue` | Blue | — | — | B1 | B1 | B2 |
| `optical` | `green` | Green | B4 | B1 | B2 | B2 | B3 |
| `optical` | `red` | Red | B5 | B2 | B3 | B3 | B4 |
| `optical` | `nir08` | Near infrared (first near-infrared channel on MSS) | B6 | B3 | B4 | B4 | B5 |
| `optical` | `nir09` | Second MSS near-infrared channel | B7 | B4 | — | — | — |
| `optical` | `swir16` | Shortwave infrared 1 | — | — | B5 | B5 | B6 |
| `optical` | `swir22` | Shortwave infrared 2 | — | — | B7 | B7 | B7 |
| `optical` | `cirrus` | Cirrus | — | — | — | — | B9 |
| `thermal` | `lwir` | TM thermal infrared or ETM+ low-gain thermal infrared | — | — | B6 | B6_VCID_1 | — |
| `thermal` | `lwir_high` | ETM+ high-gain thermal infrared | — | — | — | B6_VCID_2 | — |
| `thermal` | `lwir11` | TIRS thermal infrared 1 | — | — | — | — | B10 |
| `thermal` | `lwir12` | TIRS thermal infrared 2 | — | — | — | — | B11 |
| `pan` | `pan` | Panchromatic | — | — | — | B8 | B8 |

The spacings listed here are those of the **delivered Collection 2 products**. MSS is delivered at 60 m. Thermal infrared products are delivered at 30 m, while the native thermal detector resolutions for TM, ETM+, and TIRS are 120, 60, and 100 m, respectively. The panchromatic group retains its 15 m spacing on a separately constructed grid over the MGRS extent.

</details>

<details>
<summary>View L2 reflectance, temperature and ancillary bands</summary>

### Level-2 surface reflectance and temperature archives

The optional L2 configuration still archives early MSS observations as `mss-l1` because MSS has no official Collection 2 Level-2 product. All groups in the following L2 products use 30 m pixel spacing. [Example L2 configuration](config/example_l2.yaml)

| Product key | Landsat / sensor | `optical` name → source band | `thermal` name → source band | `ancillary` | `qa` |
|---|---|---|---|---|---|
| `tm-l2` | 4, 5 / TM | blue → SR_B1, green → SR_B2, red → SR_B3, nir08 → SR_B4, swir16 → SR_B5, swir22 → SR_B7 | surface_temperature → ST_B6 | 8 ST ancillary variables plus SR_ATMOS_OPACITY | QA_PIXEL, QA_RADSAT, SR_CLOUD_QA |
| `etm-l2` | 7 / ETM+ | blue → SR_B1, green → SR_B2, red → SR_B3, nir08 → SR_B4, swir16 → SR_B5, swir22 → SR_B7 | surface_temperature → ST_B6 | 8 ST ancillary variables plus SR_ATMOS_OPACITY | QA_PIXEL, QA_RADSAT, SR_CLOUD_QA |
| `oli-l2` | 8, 9 / OLI-TIRS | coastal → SR_B1, blue → SR_B2, green → SR_B3, red → SR_B4, nir08 → SR_B5, swir16 → SR_B6, swir22 → SR_B7 | surface_temperature → ST_B10 | 8 ST ancillary variables | QA_PIXEL, QA_RADSAT, SR_QA_AEROSOL |

The 8 ST ancillary variables are `ST_QA`, `ST_TRAD`, `ST_URAD`, `ST_DRAD`, `ST_ATRAN`, `ST_EMIS`, `ST_EMSD`, and `ST_CDIST`. **ST_QA is a continuous measure of temperature uncertainty** and belongs in `ancillary`. Bit-encoded quality flags belong in `qa`. All L1 products also retain QA_PIXEL and QA_RADSAT.

L2 omits L1's panchromatic, cirrus, and native B11 channels and is archived independently. Reflectance-only L2SR scenes are retained, with fill values and `present=false` for unavailable temperature and ancillary variables. The band registry defines the full set of variable names, units, and scale factors. You can also inspect it with `landsat-grits bands`. [Band registry](src/landsat_grits/bands.py)

</details>

<details>
<summary>View scaling and quality flags</summary>

### Values and quality flags

| Variable group | Stored values and types | Interpretation when reading |
|---|---|---|
| `optical` | `uint8` for L1 MSS/TM/ETM+, `uint16` for L1 OLI and L2 | L1 retains DN. L2 surface reflectance is `DN × 0.0000275 - 0.2`. |
| `thermal` | `uint8` for L1 TM/ETM+, `uint16` for L1 TIRS and L2 | L1 retains DN. L2 surface temperature is `DN × 0.00341802 + 149` K. |
| `pan` | `uint8` for ETM+, `uint16` for OLI | Original L1 DN at 15 m. |
| `ancillary` | Continuous L2 ancillary variables as `int16` | Apply per-band `scale/offset`. The fill value is `-9999`. |
| `qa` | Quality bits stored uniformly as `uint16` | Original bit values and `source_dtype` are preserved. Interpret the bits using the definitions for the sensor. |

Both levels retain the source product's integer values on disk. `open_group` returns those integers together with the fields needed to interpret them. For L2, apply the `valid` mask first, then convert with `data × scale + offset`. **`valid` records pixel validity. Cloud and quality screening require the QA flags.** Zero is a valid QA_RADSAT value. For L1 spectral bands, `scale=1, offset=0, unit=DN` indicates storage in DN. Physical calibration to reflectance or temperature requires coefficients from the original MTL metadata.

Variables can have different valid ranges. Use the measurement band's `valid` mask to establish image coverage. A valid zero in a quality band alone establishes neither image coverage nor clear-sky conditions.

</details>

## MGRS grids and Zarr design

The examples use `data/mgrs.parquet` in this repository. Generate it from the official grid with `landsat-grits grid` or supply your own GeoParquet. For each tile, the software projects its WGS84 polygon into the corresponding UTM zone, takes the bounding rectangle, and snaps the bounds outward to the target pixel spacing. This defines the grid before scene discovery and keeps it fixed across scenes and years. The output covers the full rectangle, including pixels outside the polygon edge. The manifest records the grid parameters and the SHA-256 of the source table.

The grid command writes only the requested tiles. It rejects missing tiles, invalid geometries, and geometries crossing the antimeridian. Each resolution is snapped independently. For the same extent, the dimensions of a 15 m array can therefore differ from twice the dimensions of its 30 m counterpart.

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

Each `.zarr` is a directory containing arrays, metadata, and compressed chunks. A product is created only if selected in the configuration and at least one scene is available. The `30m.zarr` name describes the primary grid. Within it the `pan` group uses independent 15 m coordinates. All groups share scene times and identities.

| Array or coordinate | Dimensions | Purpose |
|---|---|---|
| `data`, `valid` | `(time, bands, x, y)` | Raw data and pixel validity mask. |
| `present` | `(time, bands)` | Distinguishes a missing band from invalid pixels within a band. |
| `scale`, `offset`, `source_band`, `source_dtype` | `(time, bands)` | Numeric interpretation and original band information. |
| `time`, `scene_id`, `platform` | `(time)` | UTC observation time, source scene, and satellite identity. |
| `bands`, `x`, `y` | One-dimensional coordinates | Band names and pixel centers in projected coordinates. |
| `spatial_ref` | Scalar | Coordinate reference system (CRS). |

`x` increases eastward and `y` decreases southward. Before writing, the software transposes conventional `(y,x)` rasters to `(x,y)`. Nearest-neighbor reprojection preserves source DN and QA bit values. The `time` coordinate records each scene's actual UTC acquisition time. Scenes acquired at the same time remain separate. Mosaicking and monthly compositing are separate operations.

<details>
<summary>View chunking, scene commits, recovery and provenance</summary>

### Chunking and compression

- The archive uses **Zarr format 2**, with Blosc/Zstd compression at level 5.
- The default `data/valid` chunk shape is **`(1,1,512,512)`**. Each chunk holds one scene, one band, and one spatial window. Spatial dimensions smaller than 512 pixels use their actual size.
- A time chunk length of 1 allows new scenes to be appended without rewriting committed pixel chunks. Separate band chunks support on-demand band reads.
- Resolution and variable type determine the group. This preserves the 15 m panchromatic data and keeps quality flags separate from reflectance arrays.

This layout supports scene-by-scene appends and spatial window reads. Long, multiband archives can produce many small files. Reading a small region over many dates also accesses multiple chunks. `plan` estimates the uncompressed array size and an upper bound on the number of `data/valid` chunks. Actual disk use and network transfer volume can differ from these estimates.

### Commits, resume, and provenance

Each product store has the following companion files and directories.

```text
30m.zarr/                  # Grouped arrays
30m.zarr.commits.json       # Committed scenes and source fingerprints
30m.zarr.provenance/        # Per-scene STAC, MTL, and source raster information
30m.zarr.lock               # Single-writer lock
```

The commit ledger is updated after all groups for a scene have been written and checked. Running the same manifest again skips committed scenes with matching source fingerprints. For a failed scene, the software clears the uncommitted tail and writes the scene again. **Resume operates at scene level.** Processing stops if the commit ledger or array structure is inconsistent. [Storage design and recovery limits](docs/DESIGN.md)

Scenes are appended in order by observation time and scene identifier. Historical insertions are unsupported. Pause writes to a store while reading it. For long-term retention or migration, keep the Zarr store, commit ledger, provenance directory, and frozen manifest together.

### Read and write optimizations

- Array handles are reused for each band, and band metadata is written together for each group to reduce repeated access.
- Catalog requests support pagination and bounded retries. Planetary Computer signatures are reused within their validity period. Persisted source records omit access credentials.
- Each job indexes the local source directory once. It checks source file state before and after reading and before committing each scene.
- Before writing, the software checks the grid, bands, data types, chunks, and commit ledger for compatibility with the existing store.

</details>

## Documentation

[Quickstart](docs/QUICKSTART.md) · [Local viewer](docs/GUI.md) · [Tracks and scenes](docs/OPTICAL_TRACKS.md) · [Data sources](docs/SOURCES.md) · [Bilingual index](docs/README.md)

The detailed guides are in Chinese. The previous beta [v0.2.0b1](https://github.com/ottoKae/LandSat-GRiTS/releases/tag/v0.2.0b1) retains its original MIT license. See the [Windows and Linux CI configuration](.github/workflows/ci.yml) and [workflow runs](https://github.com/ottoKae/LandSat-GRiTS/actions/workflows/ci.yml).

## License and development

**[GRiTS Noncommercial Software License 1.0](LICENSE)**　Starting with `0.2.0b2`, project-owned code is free for noncommercial research, teaching and personal projects. **Commercial use and paid delivery are prohibited**, including paid client work by universities, internal business use and paid APIs. Earlier versions and third-party materials retain their original terms.

Satellite products and the external grid retain their respective source terms. [Notices](NOTICE.md)

[Contributing and testing](CONTRIBUTING.md) · [Release process](docs/RELEASE.md) · [v0.2.0b1 release notes](docs/RELEASE_NOTES_v0.2.0b1.md) · [Changelog](CHANGELOG.md)

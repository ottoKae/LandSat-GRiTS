<h1 align="center"><img src="assets/logo.svg" width="224" height="203" alt="LandSat-GRiTS"></h1>
<p align="center"><em>A Landsat Collection 2 spatiotemporal data cube ready for direct agentic access.</em><br>
<em>Scene-based Zarr arrays on fixed MGRS grids, grouped by sensor and product level.</em></p>
<p align="center"><strong>English</strong> | <a href="README.zh-CN.md" lang="zh-CN">简体中文</a></p>
<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.12%E2%80%933.13-3776AB?logo=python&amp;logoColor=white" alt="Python 3.12–3.13"></a>
  <a href="https://github.com/ottoKae/LandSat-GRiTS/releases/tag/v0.2.0b1"><img src="https://img.shields.io/badge/version-0.2.0b1-orange" alt="Beta release 0.2.0b1"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-237C73" alt="MIT license"></a>
</p>
<p align="center">
  <a href="https://github.com/ottoKae/LandSat-GRiTS/actions/workflows/ci.yml"><img src="https://github.com/ottoKae/LandSat-GRiTS/actions/workflows/ci.yml/badge.svg?branch=main" alt="Main branch CI"></a>
  <a href=".github/workflows/ci.yml"><img src="https://img.shields.io/badge/Windows-0078D4" alt="Tested on Windows"></a>
  <a href=".github/workflows/ci.yml"><img src="https://img.shields.io/badge/Linux-FCC624?logo=linux&amp;logoColor=black" alt="Tested on Linux"></a>
  <a href="#download-with-an-agent"><img src="https://img.shields.io/badge/Agent_Skill-Download-237C73" alt="Download with an agent"></a>
</p>

---

**LandSat-GRiTS archives Landsat Collection 2 imagery as Zarr time series on fixed MGRS grids.** It follows the S1-GRiTS approach. The archive defines the spatial grid first, reprojects each scene to it, and stacks the scenes along **`(time, bands, x, y)`**.

## Download with an agent

Open this repository in Codex and ask for the tile, dates and product you need. For example:

> Download Landsat 9 surface reflectance for Shenzhen tile 49QHE on 2025-12-17. Save it to `outputs/shenzhen-l2` and verify the archive.

To check coverage before downloading:

> Count the Landsat 9 L2 scenes for tile 49QHE on 2025-12-17. Save the manifest and stop before downloading imagery.

Codex can select the [download skill](.agents/skills/landsat-grits-download/SKILL.md) automatically, or you can name it with `$landsat-grits-download`. Agents that use the singular directory can open the [.agent/skills entry](.agent/skills/landsat-grits-download/SKILL.md). For a terminal-only workflow, follow the [CLI example below](#standalone-installation-and-examples).

## Scene archives

The archive groups scenes by **sensor family and product level**, preserving each product's full set of spectral measurement bands and quality flags. It supports MSS, TM, ETM+, and OLI/TIRS aboard Landsat 1–5 and 7–9. Landsat 6 failed to reach orbit and acquired no imagery. The default archive stores Level-1 (L1) data. Separate Level-2 (L2) archives hold surface reflectance and surface temperature.

The software supports local archiving on a single machine, frozen source manifests, scene-level resume, on-demand reads with xarray/Dask, and a local web GUI. Historical coverage depends on upstream product availability and the configured date range. A mission's inclusion in the supported list describes what the software can archive.

**Reading individual scenes and tracks within a tile.** Use `list_tracks → list_scenes → open_scene` to select a source explicitly, or `open_track` to read a single-track time series. A Landsat track identifies the WRS system and path. Each scene retains its row separately. Gaps stay unfilled, even when another track or date has coverage. [Optical track guide](docs/OPTICAL_TRACKS.md)

**Daily composites within a tile.** The optional GRiTS-Resolver `OpticalDailyResolver` groups archived scenes by UTC day and can combine different tracks on the same day. After quality filtering, it selects a complete band group per pixel and retains the source index, scene ID, track, and actual acquisition time. Daily composites can be exported to a separate `(time,bands,y,x)` Zarr store while preserving the original scene archives. The resolver applies scene-specific coefficients to return L2 physical quantities. L1 products such as MSS retain their digital numbers (DN), and missing pixels remain invalid. [Resolver setup, quality rules, and limitations](docs/RESOLVER.md)

## Standalone installation and examples

**First beta release, 0.2.0b1, under the MIT license.** Downloading, archiving, reading, and the single-scene GUI run independently of other GRiTS repositories. The optional GRiTS-Resolver provides daily, monthly, and annual composites. [Companion installation guide](docs/RESOLVER.md)

From the repository directory, using Python 3.12 or 3.13, run

```sh
python -m pip install .
python examples/offline_demo.py --output outputs/offline-demo
landsat-grits gui outputs/offline-demo/archive
```

Open http://127.0.0.1:8765 in a browser. The offline example uses synthetic data for two dates to check the installation. With uv, run `uv sync --locked` first, then prefix the demo and GUI commands with `uv run`.

For real imagery, prepare the grid, freeze the selection, then download and verify the scenes.

```sh
landsat-grits grid --tiles 49QHE --output data/mgrs.parquet
landsat-grits plan examples/shenzhen_l2.yaml --manifest outputs/shenzhen-plan.json
landsat-grits run outputs/shenzhen-plan.json
landsat-grits verify outputs/shenzhen-plan.json
landsat-grits gui outputs/shenzhen-l2
```

`grid` retrieves the official grid metadata. `plan` searches the source catalog. Image downloads begin with `run`. The quickstart covers virtual environments, offline grid conversion, local L1 imports, and path conventions. [Full quickstart](docs/QUICKSTART.md)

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

### Level-2 surface reflectance and temperature archives

The optional L2 configuration still archives early MSS observations as `mss-l1` because MSS has no official Collection 2 Level-2 product. All groups in the following L2 products use 30 m pixel spacing. [Example L2 configuration](config/example_l2.yaml)

| Product key | Landsat / sensor | `optical` name → source band | `thermal` name → source band | `ancillary` | `qa` |
|---|---|---|---|---|---|
| `tm-l2` | 4, 5 / TM | blue → SR_B1, green → SR_B2, red → SR_B3, nir08 → SR_B4, swir16 → SR_B5, swir22 → SR_B7 | surface_temperature → ST_B6 | 8 ST ancillary variables plus SR_ATMOS_OPACITY | QA_PIXEL, QA_RADSAT, SR_CLOUD_QA |
| `etm-l2` | 7 / ETM+ | blue → SR_B1, green → SR_B2, red → SR_B3, nir08 → SR_B4, swir16 → SR_B5, swir22 → SR_B7 | surface_temperature → ST_B6 | 8 ST ancillary variables plus SR_ATMOS_OPACITY | QA_PIXEL, QA_RADSAT, SR_CLOUD_QA |
| `oli-l2` | 8, 9 / OLI-TIRS | coastal → SR_B1, blue → SR_B2, green → SR_B3, red → SR_B4, nir08 → SR_B5, swir16 → SR_B6, swir22 → SR_B7 | surface_temperature → ST_B10 | 8 ST ancillary variables | QA_PIXEL, QA_RADSAT, SR_QA_AEROSOL |

The 8 ST ancillary variables are `ST_QA`, `ST_TRAD`, `ST_URAD`, `ST_DRAD`, `ST_ATRAN`, `ST_EMIS`, `ST_EMSD`, and `ST_CDIST`. **ST_QA is a continuous measure of temperature uncertainty** and belongs in `ancillary`. Bit-encoded quality flags belong in `qa`. All L1 products also retain QA_PIXEL and QA_RADSAT.

L2 omits L1's panchromatic, cirrus, and native B11 channels and is archived independently. Reflectance-only L2SR scenes are retained, with fill values and `present=false` for unavailable temperature and ancillary variables. The band registry defines the full set of variable names, units, and scale factors. You can also inspect it with `landsat-grits bands`. [Band registry](src/landsat_grits/bands.py)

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

## Reading with Python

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

`landsat_grits.reader.open_common_reflectance` reads six shared reflectance bands from `tm-l2`, `etm-l2`, and `oli-l2` stores on the same grid. These bands are `blue, green, red, nir08, swir16, swir22`. The reader applies the validity mask and scale factors. It accepts L2 products only, so **MSS L1 is excluded from the common SR view**. It preserves scene and track identity, checks grid consistency, and does not correct for differences in sensor spectral response. Specify a track such as `track="WRS2/P122"`. By default, the reader rejects input containing multiple known tracks. Set `allow_mixed_tracks=True` to read them together while keeping each scene separate, without mosaicking pixels. [Track reading examples](docs/OPTICAL_TRACKS.md)

## Documentation

Find guides for downloading, reading scenes, interpreting bands, and maintaining the archive in the [bilingual documentation index](docs/README.md). The detailed guides are in Chinese.

## License and development

The code is distributed under the MIT license. Satellite products and the external grid retain their respective source terms. [MIT license](LICENSE) · [Notices](NOTICE.md)

[Contributing and testing](CONTRIBUTING.md) · [Release process](docs/RELEASE.md) · [v0.2.0b1 release notes](docs/RELEASE_NOTES_v0.2.0b1.md) · [Changelog](CHANGELOG.md)

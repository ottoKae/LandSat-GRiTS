---
name: landsat-grits-download
description: Discover, download, resume and verify Landsat Collection 2 scene archives on fixed MGRS tiles with LandSat-GRiTS. Use for natural-language requests such as 下载 Landsat、查询景数、续传或核验归档.
---

# Download Landsat scenes

Use the repository CLI from the LandSat-GRiTS checkout. Match the requested action: a catalog search ends at `plan`; a download continues through `run` and `verify`; a resume uses the existing manifest. Report results in the user's language.

## Translate the request into a job

- Resolve the MGRS tile IDs, UTC date range, product/mission and archive destination. A place name can span several tiles. Use a supplied boundary and tile grid, or ask for tile IDs if the area is ambiguous. The CLI downloads full tiles. The Shenzhen example covers **49QHE**, one tile. A year means January 1 through December 31. Keep date-only values quoted in YAML.
- For surface reflectance, choose the L2 family matching the mission: `tm-l2` (4/5), `etm-l2` (7), or `oli-l2` (8/9). Surface temperature, when present, is in the same L2 product. Early MSS observations (1–5) are `mss-l1` in DN. Native modern L1 products are `tm-l1`, `etm-l1` and `oli-l1`. Leave cloud cover unfiltered unless the user asks for a threshold.
- Use public online access for MSS L1 and modern L2. For modern L1, use the user's unpacked TIFF/MTL directory with `access.mode: local`. Enable `aws-requester-pays` only when the user has authorized billable access. Keep credentials outside YAML. Free catalog discovery works before choosing the modern L1 pixel backend; a changed backend requires a new manifest.

## Run the job

Use an installed `landsat-grits` CLI, or `uv sync --locked` in the checkout and prefix each CLI command with `uv run --locked`. Use the [quickstart](../../../docs/QUICKSTART.md) for pip installation. Reuse a GeoParquet grid containing the requested tiles. If one is needed, create it at a **new** path with `landsat-grits grid --tiles … --output …`. The grid command accepts `--source` for an existing official KML/ZIP.

For the request “下载 2025-12-17 深圳 49QHE 的 Landsat 9 地表反射率，保存到 outputs/shenzhen-l2，并核验”, the [shipped YAML](../../../examples/shenzhen_l2.yaml) already matches. From the checkout, with a new grid and manifest:

```sh
landsat-grits grid --tiles 49QHE --output data/mgrs.parquet
landsat-grits plan examples/shenzhen_l2.yaml --manifest outputs/shenzhen-plan.json
landsat-grits run outputs/shenzhen-plan.json
landsat-grits verify outputs/shenzhen-plan.json
```

For other requests, copy the YAML to a local job file such as `config/shenzhen.local.yaml`, which Git ignores. Set `tiles`, `mgrs_path`, `start`, `end`, `missions`, `products` and `output`. If the user requests a new archive without specifying a destination, use a descriptive folder under `outputs/` and report it. Paths **inside YAML** resolve relative to that file; CLI path arguments resolve from the working directory. For multi-mission jobs, use the [L2 template](../../../config/example_l2.yaml) or [L1 template](../../../config/example.yaml) and narrow their dates and products to the request.

Read per-tile `scene_counts` from `tiles` in the saved manifest. For “只查询 / plan only”, report the selection and manifest path and stop. For a full inventory, omit `--limit-per-search`; a capped pilot selects at most that many matches per tile and catalog collection. The uncompressed-array estimate is for output sizing; it does not predict network transfer. If the catalog returns zero matches, say so explicitly.

For a download, use the frozen manifest produced for the requested job. To resume after interruption, rerun `run` on **that same manifest**, then `verify`. Committed scenes are skipped. An existing product store accepts scenes in chronological append order; use a separate output for backfilling older observations. Report written and already-committed counts from `run`, missing scenes and empty selections from `verify`, plus the archive and manifest paths. `manifest_satisfied` refers to the frozen selection, including an empty one.

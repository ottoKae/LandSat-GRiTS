# Full-tile validation helpers

For routine downloads, use `landsat-grits plan`, `run` and `verify` from the
[quickstart](../../docs/QUICKSTART.md). The scripts below run from a source
checkout. Their reusable checks have offline regression tests in [tests](../../tests/).

## Verify a completed tile

[`verify_full_tile.py`](verify_full_tile.py) accepts a frozen manifest for one
tile with exactly one scene per configured product. Each corresponding archive
must contain only that scene. It reads the original grid and decodes every local
data and validity block. By default it also compares
sampled pixels with their source assets. Use `--local-only` for an offline
archive check. Add `--check-resume` to rerun ingestion and verify that it skips
every committed scene.

Run from the repository root with the manifest, `--tile` (default `17MPU`) and
an explicit `--report` path under `logs/YYYY-MM-DD/<task>/`. Use `--help` for
the full command syntax.

## Reproduce the historical pilots

| Script | Inputs and effects |
| --- | --- |
| [`prepare_pilot.py`](prepare_pilot.py) | Searches the original 17MPU date ranges using the sibling S1-GRiTS grid. Writes a config and freezes one complete-band scene per requested product in `17mpu-pilot`. |
| [`append_second_path.py`](append_second_path.py) | Reads `oli-l2-full-verify.json` and `oli-l2-second-path-manifest.json` from `shenzhen-pilot`. After checking that the first scene passed, it appends the second OLI scene to the archive and verifies both scenes. |
| [`download.py`](download.py) | Replays the 49QHE annual pilot. **`prepare` writes across repositories**. It reads the sibling GRiTS-Resolver's `examples/shenzhen_landsat_monthly_sensors.json` and creates or verifies `examples/shenzhen_landsat_yearly_full.json` in that same checkout. Preparation expects the frozen annual inventory, 14 reused scenes and 233 additional scenes. `run` uses the frozen job list and manifests to download into separate quarterly stores. |

The 17MPU and Shenzhen scripts use the local run date in `logs/YYYY-MM-DD/<task>/`.
Annual workers share the fixed directory `logs/2026-10-22/yearly-sensors/` across
restarts. Place the required manifests, reports and job list in the corresponding
task directory before an append or resume. Git ignores these logs. Pilot imagery
is stored separately under `outputs/`.

# Development

Use Python 3.12 or 3.13. Install the repository with `uv sync --extra dev --locked`.
Run commands from the repository root:

```sh
uv run --locked ruff check src tests examples tooling/release tooling/validation
uv run --locked python -c "from pathlib import Path; Path('.test-tmp').mkdir(exist_ok=True)"
uv run --locked pytest -p no:cacheprovider --basetemp .test-tmp/dev-run
uv build --out-dir dist
```

`--basetemp` is disposable and may be cleared by pytest. Never use an archive,
project directory or shared parent as its value. Use a short dedicated path on
Windows: deeply nested test outputs can exceed the host's path-length limit.
Tests create synthetic data and
do not download satellite imagery. One optional historical compatibility check
requires `LANDSAT_GRITS_LEGACY_MGRS` pointing at the exact historical grid table;
ordinary CI skips it.

## Repository layout

| Directory | Contents |
| --- | --- |
| `src/landsat_grits/` | Installed Python package and CLI. The local viewer serves its HTML, JS and CSS from `web/` inside the package. |
| `config/` | Reusable L1 and L2 job templates. Local pilot configurations belong in the ignored `config/pilots/`. |
| `examples/` | The runnable offline demo, a Shenzhen download job and a Resolver configuration. The source distribution names these examples individually. |
| [docs/](docs/README.md) | User guides, technical reference and release documentation, indexed by task. |
| `tests/` | Offline regression tests. Use a dedicated temporary directory for generated data. |
| [tooling/validation/](tooling/validation/README.md) and `tooling/release/` | Field validation and historical pilots in the first directory, release checks and installed-wheel smoke tests in the second. |
| `assets/` and `.github/workflows/` | README artwork and GitHub automation, respectively. |

## Public documentation and private records

| Material | Where it belongs |
| --- | --- |
| English and Chinese READMEs, changelog, contributor guide and source notices | Repository root. Keep commands and band tables consistent across both READMEs. |
| Maintained user guides, storage design, release procedure and version notes | The named files under `docs/`. The beta workflow uses its version notes when publishing. |
| Instructions for reusable validation tools | `tooling/validation/README.md`. Use synthetic inputs or public scene identifiers in examples. |
| Download skill | Maintain the instructions in [.agents/skills](.agents/skills/landsat-grits-download/SKILL.md). The [.agent/skills entry](.agent/skills/landsat-grits-download/SKILL.md) points there. Both ship in the source distribution. |
| Pilot notebooks, run reports, screenshots, raw manifests and local configurations | Ignored local run directories. Keep dated reports under `logs/YYYY-MM-DD/<run-name>/` and retain evidence beside any files it references. |
| Personal notes, support correspondence and old distribution candidates | A private archive outside the checkout. Keep original checksums with artifacts. |

New Markdown is ignored by default. When adding a public guide, review its contents,
list its path in `.gitignore` and the source distribution settings in `pyproject.toml`,
and link it from the [documentation index](docs/README.md). Delete disposable copies only after verifying the
retained original. Preserve unique evidence and files required to reproduce a run.

Before a public push, review the staged filenames and diff locally. Check your Git
display name and GitHub noreply address for commits and annotated tags.
The history check accepts the maintainer's approved public address as an author
only on two-parent merges signed by GitHub. Verification uses Git, GnuPG and the
[bundled public key](tooling/release/github-web-flow.gpg) offline.
Build from a clean, reviewed checkout. Share the checked release artifacts. A ZIP of
your working directory can include ignored files, Git objects and local credentials.
Keep account paths, personal contact details and signed asset URLs out of examples,
screenshots, commit messages and issue attachments. [Pre-push and release checks](docs/RELEASE.md)

Changes to storage semantics need recovery and reader compatibility tests.

CI builds both source and wheel distributions, installs the wheel in a fresh
environment, runs the offline demo and checks bundled GUI resources. The first
`v0.2.0b1` tag publishes a GitHub prerelease only after all four matrix jobs pass.
It does not publish to PyPI or download images. See `docs/RELEASE.md`.

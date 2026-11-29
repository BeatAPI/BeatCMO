# Contributing to BeatCMO

Thanks for helping improve **BeatCMO**! Contributions are welcome — from new specialist skills and language templates (`--lang ja`, `--lang ko`, etc.) to evidence-gate improvements, cross-host polish, and bug fixes.

## Before You Start

1. **Read the core conventions:** [`_system/CONVENTIONS.md`](_system/CONVENTIONS.md) explains frontmatter metadata (`reads`, `writes`, `when_to_use`, `enhances_with`), evidence boundaries, and file layout.
2. **Keep runtime copies in sync:** Because `npx skills add` copies only `skills/`, the 4 shared scripts in `_system/scripts/` (`beatapi_env.py`, `brand_context.py`, `capability.py`, `route.py`) must remain byte-identical to `skills/start-here/scripts/`.
3. **Keep MIT notices intact:** Every `skills/<name>/LICENSE` must match the root `LICENSE`.
4. **Never commit secrets, real ad IDs, private client paths, or paid API outputs:** Keep `.env`, `brand/`, `brands/`, `campaigns/`, and `output/` untracked.

## Local Validation Checklist (Required for PRs)

Run these commands from the repository root before opening a PR (all run offline at `$0` cost):

```bash
bash _system/scripts/doctor.sh
python3 -m unittest discover -s tests -v
bash tests/install_path_test.sh
bash tests/hooks_test.sh
bash _system/scripts/check_banned.sh .
bash _system/scripts/package.sh --output-dir /tmp/beatcmo-dist
```

If you edit `skills/creative/references/MODEL_REGISTRY.md`, also run the free keyless inspect check:

```bash
bash skills/creative/scripts/verify_models.sh
```

## Good First Contributions

- Add new language dictionaries to `skills/growth-diagnosis/scripts/render_html.py` (e.g., `--lang ja`, `--lang ko`) with unit tests.
- Add industry-specific templates or references (e.g., Shopify / DTC e-commerce, dev-tools, open-source SaaS).
- Improve cross-host ergonomics for Codex, Cursor, Gemini CLI, and other Agent Skills hosts.
- Report bugs or edge cases with minimal reproducible fixtures in `tests/`.

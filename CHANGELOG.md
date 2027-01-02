# Changelog

All notable changes to **gemini-unwatermark** will be documented in this file.

## [1.1.0] - 2027-01-02

### Added
- Full-featured **CLI** (`gemini-unwatermark`) supporting:
  - Single-file and batch directory processing (`-r` / `--recursive`)
  - Custom output path (`-o` / `--output`) and `--in-place` overwrite
  - Format override (`-f png|jpeg|webp`)
  - Read-only detection (`--detect`) with `--json` output for scripts/CI
  - `--verbose`, `--quiet`, and `--version` flags
- `pyproject.toml` packaging with `gemini-unwatermark` console script entry point.
- Unit test suite in `tests/test_gemini_unwatermark.py`.
- GitHub Actions CI workflow (Python 3.10–3.13).
- `.gitignore` and `CONTRIBUTING.md`.

### Changed
- Rewrote `README.md` with clearer positioning, CLI usage, SEO-friendly documentation, FAQ, and acknowledgments.
- **No changes** were made to the watermark detection or inverse alpha compositing algorithm.

## [1.0.0]

### Added
- Initial standalone single-file release: `gemini_unwatermark.py`.
- Embedded `48×48` and `96×96` reference alpha maps.
- Fast-first detection with coarse-to-fine fallback scanning.
- Adaptive inverse alpha gain estimation with brightness-lift guards.

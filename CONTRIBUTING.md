# Contributing to `gemini-unwatermark`

Thank you for considering contributing!

## Development Setup

```bash
git clone https://github.com/hmk8386/gemini-unwatermark.git
cd gemini-unwatermark
pip install -e .
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Guidelines

- Keep `gemini_unwatermark.py` **single-file** and dependent only on the Python standard library + **Pillow**.
- Any change to watermark detection or removal math should include a test and must not degrade removal quality.
- Keep commits focused and clear.
- By contributing, you agree that your contributions are licensed under the repository's [LICENSE](LICENSE).

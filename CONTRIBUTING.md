# Contributing to Avatar Live

Check existing issues and pull requests before starting. For a change in behavior, describe the current result, the expected result and why it matters. Include the browser, source and target languages and push-to-talk sequence when relevant.

## Run the tests

From the repository root, use a fresh Python 3.12 virtual environment and run:

```sh
python -m pip install pytest
python -m pytest
```

See [CI](.github/workflows/ci.yml) for the full checks. Report skipped tests and any hardware or model dependencies. A passing unit test does not establish model quality.

## Keep the change reproducible

- For a regression, add a failing test first. A useful example for Avatar Live is a small synthetic audio fixture or a mocked language selection.
- Include the exact command and before/after result. If a metric changes, identify the data split and evaluation settings.
- Do not attach API keys, private recordings or personal information.
- Follow the [private reporting process](SECURITY.md) for security concerns.

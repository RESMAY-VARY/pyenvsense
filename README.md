# pyenvsense

Fix “no internet in Python” errors with clear explanations.

## Install
```bash
pip install pyenvsense
```

## Quickstart
```bash
pyenvsense doctor
```

## In code
```python
from pyenvsense import smart_download, diagnose

print(diagnose())
smart_download("https://example.com/file.csv", "data/file.csv")
```

If downloads are blocked (common in sandboxes / classrooms), `smart_download` raises a `DownloadError` with clear next steps.

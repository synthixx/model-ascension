# Continuous Integration

The GitHub Actions workflow in `.github/workflows/tests.yml` runs the unit tests and a CLI smoke test on Python 3.10, 3.11, and 3.12.

The workflow installs the project with normal build isolation so the declared build backend (setuptools) is installed in a clean runner. A failed matrix job does not cancel the remaining Python-version jobs.

Local equivalent:

```bash
python -m pip install pytest
python -m pip install -e .
pytest -q
ascension plan "Investigate and verify a multi-step issue"
```

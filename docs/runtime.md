# Modern Python runtime

Use Python 3.12 (tested) or 3.13 and Poetry 1.8.5. Activate an isolated
virtual environment before running `poetry install --no-root`; use
`poetry install --only main --no-root` in production. The old Python 3.9/3.10
instructions and legacy setuptools workaround do not apply to the new lockfile.

The runtime uses Django 5.2 LTS, canonical Django REST Framework, SimpleJWT,
and Uvicorn. Test tools are in the development dependency group. Run pytest
with the documented development environment and an isolated SQLite database.

The SimpleJWT upstream support matrix may lag Django/DRF releases; local
registration, login and authenticated request regressions are exercised, but
this is not a guarantee of upstream support or production compatibility.

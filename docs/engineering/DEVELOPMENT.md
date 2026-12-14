# ENG-001 development and verification

For package 0.0.2 and the engineering-only Blender lab, see
[ENG-002 lab setup](BLENDER_LAB.md). The historical 0.0.1 installation commands
below describe the accepted ENG-001 baseline.

## Versions and dependencies

- Cloud/Linux interpreter: CPython **3.12.14**, pinned in `.python-version` and CI.
- Windows verification interpreter: CPython **3.12.10**, pinned in CI. The Actions
  version manifest has no Windows 3.12.14 binary; 3.12.10 has an x64 build. This
  is a compatibility test pin, not production security/version acceptance.
- Package compatibility: Python 3.12 only (`==3.12.*`). Other patches are not the
  pinned validation target; other minor versions are not qualified.
- Build backend: **setuptools 84.2.1**, pinned in `pyproject.toml`.
- Runtime/test dependencies: none beyond the Python standard library.
- No linter or type checker is configured. Type annotations are supplemented by
  runtime input checks and tests; they do not provide authentication.

Use the isolated Codex Cloud sandbox for engineering. Never use production assets
as test fixtures. CI runs the installed package on Linux and Windows; it is not a
substitute for later qualification on the actual Windows/Blender workstation.

## Offline Cloud setup (existing provisioned build tools)

Run in the repository root. Check the provisioned interpreter and backend first:

```sh
python --version
python -c "import setuptools; print(setuptools.__version__)"
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .
python -m venv .venv-test
.venv-test/bin/python -m pip install --no-index --no-deps --find-links dist rtp-rba==0.0.1
.venv-test/bin/python scripts/check.py
.venv-test/bin/rba --repository .
```

Use a fresh virtual environment. The runtime venv does not inherit system site
packages; build tools are needed only by the wheel builder. `--no-build-isolation`
uses the provisioned backend, so verify it is exactly the version above. Missing
build tools are a setup blocker: obtain the pinned tool through an authorized
environment provisioning process or approved offline wheelhouse. Do not widen
Cloud networking or add credentials to work around a blocked download.

## Windows PowerShell

Provision CPython 3.12.10 and the pinned build backend through approved channels.
The following commands use the Python launcher and require no activation script:

```powershell
py -3.12 --version
py -3.12 -c "import setuptools; print(setuptools.__version__)"
py -3.12 -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .
py -3.12 -m venv .venv-test
.\.venv-test\Scripts\python.exe -m pip install --no-index --no-deps --find-links dist rtp-rba==0.0.1
.\.venv-test\Scripts\python.exe scripts/check.py
.\.venv-test\Scripts\rba.exe --repository .
```

`py -3.12` selects a minor version; explicitly verify Windows patch 3.12.10. Quote
repository paths with spaces. `.gitattributes` preserves LF doctrine bytes across
Windows and Linux. Do not normalize or edit governing documents to fix a digest
failure; investigate the checkout/revision and use reviewed engineering updates.

## Tests and CI

`python scripts/check.py` runs standard-library unittest discovery and rejects an
empty suite. The direct equivalent is `python -m unittest discover -s tests -v`.
Tests require an installed package and the repository fixtures. CLI subprocesses
run outside the checkout to verify package installation, not accidental imports
from the source directory. Rebuild/reinstall after source changes.

GitHub Actions triggers on pull requests to `main` and pushes to `main`, with
Linux Python 3.12.14 / Windows Python 3.12.10 and the pinned build backend. Provisioning that
backend in GitHub-hosted CI uses PyPI; the subsequent package installation has
network and dependency resolution disabled. This does not change the Cloud
sandbox's restricted network policy. Actions are pinned to commit hashes, use
read-only repository permissions and have a ten-minute job timeout. No secrets,
paid API calls, deployment or Blender downloads are configured.

Negative CLI check:

```sh
rba --repository . --tool geometry.write
```

Expected: exit 2, a human-readable denial on stderr, no result on stdout, no
geometry writes. Missing/changed doctrine also returns exit 2. A successful
summary reports version 1.0.0, document digests and `mutation_enabled: false`.

Symlink tests are skipped with an explicit reason if the Windows account lacks
link privileges. A skipped test is not a pass. Junction/reparse coverage and
race-resistant filesystem isolation are future requirements before writes.

## Review workflow

Branch from reviewed `main`, make bounded changes, run checks, record actual
results and limitations in `reports/`, and submit a PR for Project Management.
Do not self-merge, deploy, modify North Star or assume CI success grants production
authority. Governing document changes require the appropriate authority and a
reviewed harness pin update. The old smoke branch remains independently intact.

`.gitignore` excludes common credentials, local state, generated outputs and
large production assets. It is a convenience, not a secret scanner or access
control: review staged files before committing, especially in this public repo.

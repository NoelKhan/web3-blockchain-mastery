"""Smoke test: every script in this project runs to completion without errors.

Each script runs in its own process, from a scratch copy of the project (so
plots and data files it writes don't land in the working tree), with a
non-interactive matplotlib backend and no stdin. Runtime warnings (overflow,
divide by zero, invalid values) fail the run, so a numeric bug can't pass.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT = 180

# Scripts that aren't run here, and why (path relative to the project root).
SKIP: dict[str, str] = {
    "run_demos.py": "interactive menu that waits for keyboard input",
}

# Folders that never hold this project's scripts (installed packages, caches, build output).
EXCLUDE = {"node_modules", "__pycache__", ".venv", "venv", "artifacts", "cache", "out", "typechain-types"}


def scripts():
    for path in sorted(ROOT.rglob("*.py")):
        rel = path.relative_to(ROOT)
        if rel.parts[0] in {"tests", "test"} or not EXCLUDE.isdisjoint(rel.parts):
            continue
        yield rel.as_posix()


@pytest.fixture(scope="session")
def workdir(tmp_path_factory):
    dst = tmp_path_factory.mktemp("run") / ROOT.name
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("tests", "test", ".pytest_cache", *EXCLUDE))
    return dst


@pytest.mark.parametrize("script", list(scripts()))
def test_script_runs(script, workdir):
    if script in SKIP:
        pytest.skip(SKIP[script])
    path = workdir / script
    env = dict(
        os.environ,
        MPLBACKEND="Agg",
        PYTHONPATH=os.pathsep.join([str(path.parent), str(workdir)]),
    )
    result = subprocess.run(
        [sys.executable, "-W", "error::RuntimeWarning", path.name],
        cwd=path.parent,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=TIMEOUT,
    )
    assert result.returncode == 0, result.stderr[-4000:] or result.stdout[-4000:]

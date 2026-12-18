"""The issue runner's own config, pinned to what this repository actually is.

The runner reads .pi/work.json at the run's base commit only, so before this
file existed no run could start here: it handed back with verify.test unset.
The file is a gate file (AGENTS.md), so a work cycle must not edit it, and
these assertions are the mechanical half of keeping it true: prose is
convention, not enforcement.

verify-cmd predates it and nothing pinned the two together. A drift there or
here is invisible until an external reviewer notices, so both files are read
in this test and compared, not one against a hand-copied string.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from _harness import REPO

WORK_JSON = REPO / ".pi" / "work.json"
VERIFY_CMD = REPO / ".pi" / "verify-cmd"

# Runner metacharacters: a template carrying one was meant for a shell, which
# is not how the per-file runner executes.
SHELL_METACHARACTERS = re.compile(r"[;&|`$<>\"'\\\n\r]")


def _config(root: Path = REPO) -> dict:
    """Parsed .pi/work.json under some repo root, so the absence case runs too."""
    return json.loads((root / ".pi" / "work.json").read_text(encoding="utf-8"))


def test_work_json_exists_and_parses():
    assert WORK_JSON.is_file(), ".pi/work.json is missing: the runner refuses any run"
    assert _config().get("version") == 1, "version must be exactly 1"


def test_per_file_runner_is_argv_form_with_one_whole_word_file_placeholder():
    test = _config()["verify"]["test"]
    assert not SHELL_METACHARACTERS.search(test), f"a shell metacharacter in {test!r}"
    assert len(test.split("{file}")) - 1 == 1, f"{{file}} must appear exactly once: {test!r}"
    words = test.split()
    assert "{file}" in words, "{file} must be a whole argv word, not glued to a name"
    assert any(w.rsplit("/", 1)[-1] in ("pytest", "py.test") for w in words), (
        f"no argv word names pytest, so the derived roster writes no report: {test!r}"
    )


def test_tiers_agree_with_verify_cmd():
    full = VERIFY_CMD.read_text(encoding="utf-8").rstrip("\n")
    verify = _config()["verify"]
    assert verify["full"] == full, "verify.full must be .pi/verify-cmd verbatim"
    assert verify["fast"] == full.split(" && ")[0], "verify.fast must be the ruff half"


def test_roster_has_a_suite_to_enumerate():
    verify = _config()["verify"]
    test_dir, glob = verify["testDir"], verify["testGlob"]
    assert (REPO / test_dir).is_dir(), f"verify.testDir names no directory: {test_dir}"
    assert glob.count("*") == 1 and "." in glob[glob.index("*") + 1 :], (
        f"testGlob needs one '*' and an extension: {glob!r}"
    )
    assert sorted((REPO / test_dir).rglob(glob)), f"{glob} matches no test under {test_dir}/"


def test_no_auto_merge_key():
    assert "autoMerge" not in _config(), "merge authority lives in AGENTS.md, not a gate file"


def test_absent_file_fails_the_pin(tmp_path):
    with pytest.raises(FileNotFoundError):
        _config(tmp_path)

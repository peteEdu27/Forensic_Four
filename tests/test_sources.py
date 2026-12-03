# tests/test_sources.py - checks for src/sources.py (the Data Sources tab)

from pathlib import Path

import pytest

from src.sources import DETAILS, SOURCES

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("source", SOURCES, ids=lambda s: s["name"])
def test_every_source_is_complete(source):
    for key in ["name", "what", "link"] + [key for _, key in DETAILS]:
        assert source[key].strip(), key
    assert source["link"].startswith("https://")


@pytest.mark.parametrize("source", SOURCES, ids=lambda s: s["name"])
def test_the_download_script_exists(source):
    assert (ROOT / source["built_by"]).exists()


def test_source_names_are_unique():
    names = [s["name"] for s in SOURCES]
    assert len(names) == len(set(names))

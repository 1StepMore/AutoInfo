"""Guard around ``save_config``: never silently drop the deployment's domains.

Issue #1069: a CLI branch loaded a config that carried only ``llm`` and saved it
back to the project file, which cut a 21-domain deployment down to a 123-byte
``llm:`` stub. ``autoinfo status`` then failed with "No active domains
configured" and the nightly gap report reused yesterday's numbers.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from autoinfo.config import Config, DomainConfig, load_config, save_config


def _write_config(path: Path, domains: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = {
        "project": {"name": "deployment", "created_at": ""},
        "llm": {"provider": "openai", "model": "m", "api_key": "k", "base_url": "u"},
        "domains": [
            {"name": name, "active": True, "sources": [], "topics": []} for name in domains
        ],
    }
    path.write_text(yaml.dump(raw, sort_keys=False), encoding="utf-8")


def test_saving_a_config_without_domains_does_not_wipe_the_file(tmp_path: Path) -> None:
    path = tmp_path / ".autoinfo" / "config.yaml"
    _write_config(path, ["medical-research", "online-video"])
    before = path.read_bytes()

    with pytest.raises(ValueError, match="domain"):
        save_config(Config(), path)

    assert path.read_bytes() == before, "the deployment config must be left untouched"


def test_saving_a_config_that_has_domains_still_writes(tmp_path: Path) -> None:
    path = tmp_path / ".autoinfo" / "config.yaml"
    config = Config(domains=[DomainConfig(name="medical-research")])

    save_config(config, path)

    reloaded = load_config(path)
    assert [d.name for d in reloaded.domains] == ["medical-research"]


def test_saving_a_new_file_is_unaffected(tmp_path: Path) -> None:
    path = tmp_path / ".autoinfo" / "config.yaml"

    save_config(Config(), path)

    assert path.is_file()
    assert yaml.safe_load(path.read_text(encoding="utf-8"))["domains"] == []

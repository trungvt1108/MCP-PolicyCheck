"""Release artifact selection must reject stale and ambiguous build output."""

from pathlib import Path

import pytest

from scripts.release_smoke import select_distributions


def test_current_distribution_directory_and_explicit_file(tmp_path: Path) -> None:
    wheel = tmp_path / "mcp_injection_arena-0.1.1-py3-none-any.whl"
    source = tmp_path / "mcp_injection_arena-0.1.1.tar.gz"
    wheel.touch()
    source.touch()
    assert set(select_distributions(tmp_path, "0.1.1")) == {wheel, source}
    assert select_distributions(wheel, "0.1.1") == [wheel]
    assert select_distributions(source, "0.1.1") == [source]


@pytest.mark.parametrize("kind", ["empty", "missing-source", "old", "multiple"])
def test_stale_or_ambiguous_artifacts_are_rejected(tmp_path: Path, kind: str) -> None:
    if kind != "empty":
        (tmp_path / "mcp_injection_arena-0.1.1-py3-none-any.whl").touch()
    if kind in {"old", "multiple"}:
        (tmp_path / "mcp_injection_arena-0.1.0-py3-none-any.whl").touch()
    if kind == "multiple":
        (tmp_path / "mcp_injection_arena-0.1.1.tar.gz").touch()
    with pytest.raises(ValueError, match="current-version"):
        select_distributions(tmp_path, "0.1.1")


def test_explicit_old_wheel_cannot_validate_current_release(tmp_path: Path) -> None:
    wheel = tmp_path / "mcp_injection_arena-0.1.0-py3-none-any.whl"
    wheel.touch()
    with pytest.raises(ValueError, match="current-version"):
        select_distributions(wheel, "0.1.1")

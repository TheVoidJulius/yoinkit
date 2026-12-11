import pytest

from yoinkit import settings
from tests.test_web import request, server  # noqa: F401  (fixture)


@pytest.fixture(autouse=True)
def config_in_tmp(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "config_dir", lambda: tmp_path / "config")


def test_save_and_load(tmp_path):
    assert settings.saved_output() is None
    settings.save(output_dir=str(tmp_path / "vids"))
    assert settings.saved_output() == tmp_path / "vids"
    settings.save(other=1)
    assert settings.load() == {"output_dir": str(tmp_path / "vids"), "other": 1}


def test_corrupt_file_is_ignored(tmp_path):
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "settings.json").write_text("{not json")
    assert settings.load() == {}


def test_usable_folder(tmp_path):
    assert settings.usable_folder(str(tmp_path / "new" / "dir")).is_dir()
    with pytest.raises(ValueError, match="full folder path"):
        settings.usable_folder("relative/path")
    with pytest.raises(ValueError):
        settings.usable_folder("")


def test_folder_endpoint(server, tmp_path, monkeypatch):  # noqa: F811
    target = tmp_path / "chosen"
    status, body = request(server, "/api/folder", {"path": str(target)})
    assert status == 200 and target.is_dir()
    assert settings.saved_output() == target.resolve()
    status, body = request(server, "/api/folder", {"path": "nope"})
    assert status == 400

    monkeypatch.setattr(settings, "pick_folder", lambda start: None)
    status, body = request(server, "/api/folder", {"pick": True})
    assert status == 200 and b"cancelled" in body

    status, _ = request(server, "/api/folder", {"path": str(target)}, headers={"Origin": "chrome-extension://abc"})
    assert status == 403

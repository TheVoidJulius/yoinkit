from yoinkit import settings, updates


def test_version_compare():
    assert updates.newer("0.7.1", "0.7.0")
    assert updates.newer("1.0.0", "0.9.9")
    assert not updates.newer("0.7.0", "0.7.0")
    assert not updates.newer("0.6.9", "0.7.0")


def test_status_uses_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "config_dir", lambda: tmp_path)
    settings.save(update={"latest": "99.0.0", "checked": 0})
    assert updates.UpdateChecker().status()["version"] == "99.0.0"
    assert updates.UpdateChecker(enabled=False).status() is None
    settings.save(update={"latest": "0.0.1", "checked": 0})
    assert updates.UpdateChecker().status() is None

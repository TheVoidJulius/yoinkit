import pytest

from vidsnag import core


@pytest.mark.parametrize("url, platform", [
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "youtube"),
    ("https://youtu.be/dQw4w9WgXcQ", "youtube"),
    ("https://m.youtube.com/shorts/abc123", "youtube"),
    ("https://www.instagram.com/reel/C1234/", "instagram"),
    ("https://x.com/user/status/123", "twitter"),
    ("https://twitter.com/user/status/123", "twitter"),
    ("https://mobile.twitter.com/user/status/123", "twitter"),
    ("https://www.tiktok.com/@user/video/123", "tiktok"),
    ("https://vm.tiktok.com/ZM123/", "tiktok"),
    ("https://vimeo.com/123", None),
    ("https://notyoutube.com/watch?v=1", None),
    ("https://youtube.com.evil.example/watch", None),
    ("not a url", None),
])
def test_detect_platform(url, platform):
    assert core.detect_platform(url) == platform


def test_find_url_in_text():
    text = "look at this (https://www.tiktok.com/@a/video/1). also https://example.com"
    assert core.find_url(text) == "https://www.tiktok.com/@a/video/1"
    assert core.find_url("https://example.com only") is None
    assert core.find_url("") is None


@pytest.mark.parametrize("quality", core.QUALITIES)
def test_format_for_every_preset(quality):
    fmt, sort = core.format_for(quality)
    assert fmt
    if quality.isdigit():
        assert f"height<={quality}" in fmt


def test_format_compatible_prefers_h264():
    _, sort = core.format_for("1080", compatible=True)
    assert "vcodec:h264" in sort


def test_unknown_quality():
    with pytest.raises(ValueError):
        core.format_for("8k")


def test_audio_options_convert_to_mp3(tmp_path):
    opts = core.build_options("audio", tmp_path)
    assert opts["postprocessors"][0]["preferredcodec"] == "mp3"
    assert "merge_output_format" not in opts


def test_video_options_merge_to_mp4(tmp_path):
    opts = core.build_options("720", tmp_path, cookies_from_browser="firefox")
    assert opts["merge_output_format"] == "mp4"
    assert opts["cookiesfrombrowser"] == ("firefox",)

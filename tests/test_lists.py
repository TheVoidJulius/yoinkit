import pytest

from yoinkit import lists
from yoinkit.jobs import Job, JobManager


@pytest.mark.parametrize("url, expected", [
    ("https://www.youtube.com/playlist?list=PL123", ("playlist", "https://www.youtube.com/playlist?list=PL123")),
    ("https://www.youtube.com/@NASA", ("channel", "https://www.youtube.com/@NASA/videos")),
    ("https://youtube.com/@NASA/shorts", ("channel", "https://www.youtube.com/@NASA/shorts")),
    ("https://www.youtube.com/channel/UC123/featured", ("channel", "https://www.youtube.com/channel/UC123/videos")),
    ("https://www.tiktok.com/@some.user", ("profile", "https://www.tiktok.com/@some.user")),
    ("https://www.instagram.com/nasa/", ("profile", "https://www.instagram.com/nasa/")),
    ("https://x.com/NASA/media", ("profile", "https://x.com/NASA")),
])
def test_list_links(url, expected):
    assert lists.classify(url) == expected


@pytest.mark.parametrize("url", [
    "https://www.youtube.com/watch?v=abc",
    "https://www.youtube.com/watch?v=abc&list=PL1",  # a video; the playlist is offered separately
    "https://youtu.be/abc",
    "https://www.youtube.com/shorts/abc",
    "https://www.instagram.com/p/ABC/",
    "https://www.instagram.com/reel/ABC/",
    "https://x.com/NASA/status/123",
    "https://x.com/home",
    "https://www.tiktok.com/@u/video/1",
])
def test_single_links_are_not_lists(url):
    assert lists.classify(url) is None


def test_playlist_of_watch_link():
    assert lists.playlist_of("https://www.youtube.com/watch?v=a&list=PL9") == "https://www.youtube.com/playlist?list=PL9"
    assert lists.playlist_of("https://www.youtube.com/watch?v=a&list=RDabc") is None  # auto mix
    assert lists.playlist_of("https://www.youtube.com/watch?v=a") is None


def test_unsupported_profiles_explain_why():
    with pytest.raises(lists.Unsupported, match="X/Twitter"):
        lists.read("https://x.com/NASA")
    with pytest.raises(lists.Unsupported, match="logged-in"):
        lists.read("https://www.instagram.com/nasa/")


def test_list_progress_and_clear(tmp_path):
    m = JobManager(output_dir=tmp_path)
    group = Job(1, "https://www.youtube.com/playlist?list=PL1", "best", "youtube", status="queued",
                kind="list", title="Mix", total=3)
    kids = [Job(i, f"https://youtu.be/{i}", "best", "youtube", group=1, folder="Mix") for i in (2, 3, 4)]
    kids[0].status, kids[0].percent = "finished", 100
    kids[1].status, kids[1].percent = "downloading", 50
    m._jobs = {j.id: j for j in [group, *kids]}
    top = next(j for j in m.list() if j["id"] == 1)
    assert top["status"] == "downloading" and top["done"] == 1 and top["percent"] == 50.0

    m.cancel_pending(1)
    assert kids[2].status == "error" and kids[2].error == "Skipped"
    m.clear_done()
    assert 1 in m._jobs  # one item still downloading
    kids[1].status = "finished"
    m.clear_done()
    assert m._jobs == {}

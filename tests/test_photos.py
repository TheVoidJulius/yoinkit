import io

from yoinkit import photos


def test_title_trims_links_and_long_text():
    t = photos._title("NASA", "Seven images. " + "word " * 30 + "https://t.co/abc", "x")
    assert t.startswith("NASA - Seven images.")
    assert "https://" not in t
    assert t.endswith("…")
    assert photos._title(None, None, "fallback") == "fallback"


def test_instagram_carousel_mixed():
    info = {
        "_type": "playlist", "id": "ABC", "channel": "nasa", "description": "Hello",
        "entries": [
            {"id": "1", "formats": [], "thumbnail": "https://img/1.jpg"},
            {"id": "2", "formats": [{"url": "v"}], "thumbnail": "https://img/2.jpg"},
            {"id": "3", "thumbnail": "https://img/3.jpg"},
        ],
    }
    post = photos.instagram_post(info)
    assert post.photos == ["https://img/1.jpg", "https://img/3.jpg"]
    assert post.videos == 1
    assert post.title == "nasa - Hello"
    assert post.id == "ABC"


def test_instagram_single_photo():
    post = photos.instagram_post({"id": "P1", "channel": "a", "formats": [], "thumbnail": "https://img/p.jpg"})
    assert post.photos == ["https://img/p.jpg"] and post.videos == 0


class _FakeIE:
    def __init__(self, status):
        self.status = status

    def initialize(self):
        pass

    def _extract_status(self, twid):
        return self.status


class _FakeResp(io.BytesIO):
    def __init__(self, data, ctype):
        super().__init__(data)
        self.headers = {"Content-Type": ctype}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _FakeYDL:
    def __init__(self, status=None):
        self.status = status
        self.requested = []

    def get_info_extractor(self, name):
        return _FakeIE(self.status)

    def urlopen(self, req):
        self.requested.append(req.url)
        return _FakeResp(b"\xff\xd8 jpeg bytes", "image/jpeg")


def test_twitter_photos_use_original_size():
    status = {
        "full_text": "Look https://t.co/x",
        "user": {"name": "NASA"},
        "extended_entities": {"media": [
            {"type": "photo", "media_url_https": "https://pbs.twimg.com/media/AAA.jpg"},
            {"type": "photo", "media_url_https": "https://pbs.twimg.com/media/BBB.png"},
            {"type": "video", "media_url_https": "https://pbs.twimg.com/thumb.jpg"},
        ]},
    }
    post = photos.twitter_post(_FakeYDL(status), "https://x.com/NASA/status/123")
    assert post.photos == [
        "https://pbs.twimg.com/media/AAA?format=jpg&name=orig",
        "https://pbs.twimg.com/media/BBB?format=png&name=orig",
    ]
    assert post.videos == 1
    assert post.title == "NASA - Look"


def test_twitter_non_status_link():
    assert photos.twitter_post(_FakeYDL({}), "https://x.com/NASA") is None


def test_tiktok_photo_url():
    assert photos.is_tiktok_photo("https://www.tiktok.com/@user/photo/7300000000000000000")
    assert not photos.is_tiktok_photo("https://www.tiktok.com/@user/video/7300000000000000000")


def test_save_numbers_files(tmp_path):
    post = photos.Post(id="9", title="A: b/c", photos=["https://x/1", "https://x/2"])
    ydl = _FakeYDL()
    steps = []
    files = photos.save(ydl, post, tmp_path, referer="https://x", on_step=lambda i, n: steps.append((i, n)))
    assert len(files) == 2 and steps == [(1, 2), (2, 2)]
    assert all(f.endswith(".jpg") for f in files)
    assert " 01.jpg" in files[0] and " 02.jpg" in files[1]
    assert (tmp_path / files[0].split("\\")[-1].split("/")[-1]).read_bytes().startswith(b"\xff\xd8")


def test_save_single_photo_has_no_number(tmp_path):
    post = photos.Post(id="9", title="t", photos=["https://x/1"])
    files = photos.save(_FakeYDL(), post, tmp_path, referer="https://x")
    assert files[0].endswith("t [9].jpg")

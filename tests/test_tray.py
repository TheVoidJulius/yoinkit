from yoinkit import tray


def test_icon_sizes():
    for size in (16, 32, 64, 256):
        img = tray.icon_image(size)
        assert img.size == (size, size) and img.mode == "RGBA"
        assert img.getpixel((size // 2, size // 2))[3] == 255  # solid in the middle


def test_busy_icon_differs():
    assert tray.icon_image(64, busy=True).tobytes() != tray.icon_image(64).tobytes()

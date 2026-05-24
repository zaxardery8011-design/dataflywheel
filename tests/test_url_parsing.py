import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from main import is_youtube_url


def test_accepts_standard_watch_url():
    assert is_youtube_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")


def test_accepts_short_url():
    assert is_youtube_url("https://youtu.be/dQw4w9WgXcQ")


def test_accepts_mobile_url():
    assert is_youtube_url("https://m.youtube.com/watch?v=dQw4w9WgXcQ")


def test_accepts_shorts():
    assert is_youtube_url("https://www.youtube.com/shorts/abc123XYZ_-")


def test_accepts_url_in_message():
    assert is_youtube_url("hey check this https://youtu.be/dQw4w9WgXcQ thx")


def test_rejects_non_youtube():
    assert not is_youtube_url("https://vimeo.com/12345")


def test_rejects_plain_text():
    assert not is_youtube_url("hello world")


def test_rejects_empty():
    assert not is_youtube_url("")


def test_rejects_none():
    assert not is_youtube_url(None)

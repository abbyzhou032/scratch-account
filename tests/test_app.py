from datetime import datetime

from scraper import Post, filter_posts


def test_filter_posts_within_date_range():
    posts = [
        Post(datetime(2024, 1, 1, 10, 0, 0), "a", "u1"),
        Post(datetime(2024, 1, 3, 10, 0, 0), "b", "u2"),
        Post(datetime(2024, 1, 6, 10, 0, 0), "c", "u3"),
    ]

    filtered = filter_posts(posts, datetime(2024, 1, 2), datetime(2024, 1, 5))

    assert len(filtered) == 1
    assert filtered[0].content == "b"

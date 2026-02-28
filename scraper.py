from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable
from uuid import uuid4

try:
    import snscrape.modules.twitter as sntwitter
except Exception:  # pragma: no cover - optional import error surfaced via API
    sntwitter = None


@dataclass
class Post:
    published_at: datetime
    content: str
    url: str


def parse_date(date_text: str) -> datetime:
    return datetime.strptime(date_text, "%Y-%m-%d")


def filter_posts(posts: Iterable[Post], start: datetime, end: datetime) -> list[Post]:
    return [
        post
        for post in posts
        if start.date() <= post.published_at.date() <= end.date()
    ]


def fetch_twitter_posts(username: str, start: datetime, end: datetime, limit: int) -> list[Post]:
    if sntwitter is None:
        raise RuntimeError("snscrape 未安装或导入失败，无法抓取内容。")

    scraper = sntwitter.TwitterUserScraper(username)
    posts: list[Post] = []

    for item in scraper.get_items():
        post_date = item.date.replace(tzinfo=None)
        if post_date.date() < start.date():
            break
        if post_date.date() > end.date():
            continue

        posts.append(
            Post(
                published_at=post_date,
                content=item.rawContent,
                url=item.url,
            )
        )

        if len(posts) >= limit:
            break

    return posts


def create_word_report(username: str, posts: list[Post], export_dir: Path) -> Path:
    export_dir.mkdir(parents=True, exist_ok=True)

    from docx import Document

    document = Document()
    document.add_heading(f"账号 {username} 内容汇总", level=1)
    document.add_paragraph(f"导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    document.add_paragraph(f"内容条数：{len(posts)}")

    for index, post in enumerate(posts, start=1):
        document.add_heading(f"第 {index} 条", level=2)
        document.add_paragraph(f"时间：{post.published_at.strftime('%Y-%m-%d %H:%M:%S')}")
        document.add_paragraph(f"链接：{post.url}")
        document.add_paragraph("内容：")
        document.add_paragraph(post.content)

    filename = f"{username}_{uuid4().hex}.docx"
    filepath = export_dir / filename
    document.save(filepath)
    return filepath

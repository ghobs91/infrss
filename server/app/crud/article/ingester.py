"""Central module for ingesting articles - handles bulk creation and content deduplication."""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import undefer_group

from app.core.constants import ARTICLE_INGEST_BATCH_SIZE
from app.models.article import ArticleContent, FeedArticle
from app.typing.entries import ArticleCreate
from app.utils.hashing import get_content_hash, get_guid_hash


async def create_articles_batch(db: AsyncSession, *, articles_data: list[ArticleCreate]) -> list[FeedArticle]:
    """Create multiple articles in batch using optimized bulk inserts."""
    if not articles_data:
        return []

    current_time = datetime.now(timezone.utc)

    content_mappings = []
    all_articles_by_link: dict[str, list[ArticleCreate]] = {}

    for article_in in articles_data:
        link_str = str(article_in.link)

        if link_str not in all_articles_by_link:
            all_articles_by_link[link_str] = []
            content_mappings.append(
                {
                    "title": article_in.title,
                    "link": link_str,
                    "content_hash": get_content_hash(link_str),
                    "description": article_in.description,
                    "content": article_in.content,
                    "author": article_in.author,
                    "image_url": (str(article_in.image_url) if article_in.image_url else None),
                    "tags": article_in.tags,
                }
            )
        all_articles_by_link[link_str].append(article_in)

    link_to_content_id: dict[str, UUID] = {}
    for start in range(0, len(content_mappings), ARTICLE_INGEST_BATCH_SIZE):
        content_chunk = content_mappings[start : start + ARTICLE_INGEST_BATCH_SIZE]
        content_insert_stmt = pg_insert(ArticleContent).values(content_chunk)
        content_insert_stmt = content_insert_stmt.on_conflict_do_nothing(index_elements=["content_hash"]).returning(
            ArticleContent.id, ArticleContent.link
        )

        content_result = await db.execute(content_insert_stmt)
        content_rows = list(content_result.fetchall())

        returned_links = {row.link for row in content_rows}
        missing_links = [mapping["link"] for mapping in content_chunk if mapping["link"] not in returned_links]

        if missing_links:
            existing_content_result = await db.execute(
                select(ArticleContent.id, ArticleContent.link).where(ArticleContent.link.in_(missing_links))
            )
            content_rows.extend(existing_content_result.fetchall())

        link_to_content_id.update({row.link: row.id for row in content_rows})

    await db.flush()

    article_mappings = []
    for link_str, articles_list in all_articles_by_link.items():
        content_id = link_to_content_id.get(link_str)
        if content_id:
            for article_in in articles_list:
                article_mappings.append(
                    {
                        "feed_id": article_in.feed_id,
                        "content_id": content_id,
                        "guid_hash": get_guid_hash(article_in.guid, fallback_link=link_str),
                        "published_at": article_in.published_at,
                        "created_at": current_time,
                    }
                )

    if not article_mappings:
        return []

    created_articles_list = []
    for start in range(0, len(article_mappings), ARTICLE_INGEST_BATCH_SIZE):
        article_chunk = article_mappings[start : start + ARTICLE_INGEST_BATCH_SIZE]
        article_insert_stmt = pg_insert(FeedArticle).values(article_chunk)
        article_returning_stmt = article_insert_stmt.on_conflict_do_nothing(
            index_elements=["feed_id", "guid_hash"]
        ).returning(
            FeedArticle.id,
            FeedArticle.feed_id,
            FeedArticle.guid_hash,
            FeedArticle.content_id,
            FeedArticle.published_at,
            FeedArticle.created_at,
        )

        result = await db.execute(article_returning_stmt)
        for article_data_tuple in result.fetchall():
            created_articles_list.append(
                FeedArticle(
                    id=article_data_tuple[0],
                    feed_id=article_data_tuple[1],
                    guid_hash=article_data_tuple[2],
                    content_id=article_data_tuple[3],
                    published_at=article_data_tuple[4],
                    created_at=article_data_tuple[5],
                )
            )

    await db.flush()

    return created_articles_list


async def upsert_article_content(
    db: AsyncSession, article_in: ArticleCreate, update_title_if_changed: bool = False
) -> ArticleContent:
    """
    Upsert a single article content entry.
    Used for clipped articles or single-item ingestion.
    """
    content_hash = get_content_hash(article_in.link)

    values = {
        "title": article_in.title,
        "link": str(article_in.link),
        "content_hash": content_hash,
        "description": article_in.description,
        "content": article_in.content,
        "author": article_in.author,
        "image_url": str(article_in.image_url) if article_in.image_url else None,
    }

    stmt = pg_insert(ArticleContent).values(values)

    if update_title_if_changed:
        stmt = stmt.on_conflict_do_update(
            index_elements=["content_hash"],
            set_={
                "title": stmt.excluded.title,
                # Keep previously stored values when this save didn't provide them
                "image_url": func.coalesce(stmt.excluded.image_url, ArticleContent.image_url),
                "description": func.coalesce(stmt.excluded.description, ArticleContent.description),
                "content": func.coalesce(func.nullif(stmt.excluded.content, ""), ArticleContent.content),
            },
        )
    else:
        # Force return of existing row if conflict
        stmt = stmt.on_conflict_do_update(
            index_elements=["content_hash"],
            set_={"content_hash": stmt.excluded.content_hash},
        )

    stmt = stmt.returning(ArticleContent.id)
    result = await db.execute(stmt)
    content_id = result.scalar_one()
    await db.flush()

    loaded_result = await db.execute(
        select(ArticleContent).options(undefer_group("content_details")).where(ArticleContent.id == content_id)
    )
    return loaded_result.scalar_one()

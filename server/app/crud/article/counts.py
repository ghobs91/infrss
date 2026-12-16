"""Article count queries"""

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.article.read_state import read_article_ids_subquery, read_content_ids_subquery
from app.models.article import FeedArticle, UserEntry
from app.models.feed import FeedSubscription


def _unread_articles_query(*, user_id: UUID) -> Select:
    """Articles belonging to the user's subscriptions that are not marked read.

    Both read-link columns are excluded, so an entry written against either
    ``feed_article_id`` or ``content_id`` marks the article read.
    """
    return (
        select(FeedArticle.feed_id, FeedArticle.id, FeedArticle.published_at)
        .join(FeedSubscription, FeedArticle.feed_id == FeedSubscription.feed_id)
        .where(
            FeedSubscription.user_id == user_id,
            or_(
                FeedSubscription.last_read_cutoff.is_(None),
                FeedArticle.published_at > FeedSubscription.last_read_cutoff,
            ),
            FeedArticle.id.not_in(read_article_ids_subquery(user_id)),
            FeedArticle.content_id.not_in(read_content_ids_subquery(user_id)),
        )
    )


async def get_unread_counts_per_feed(
    db: AsyncSession,
    *,
    user_id: UUID,
) -> dict[UUID, int]:
    """
    Get unread article counts for each feed subscription.

    Returns a dict mapping feed_id -> unread_count.
    Uses cutoff-based logic: articles after cutoff that aren't explicitly marked read.
    """
    unread = _unread_articles_query(user_id=user_id).subquery()
    stmt = select(unread.c.feed_id, func.count(unread.c.id).label("unread_count")).group_by(unread.c.feed_id)

    result = await db.execute(stmt)
    return {row.feed_id: row.unread_count for row in result.all()}


async def count_read_later_articles(
    db: AsyncSession,
    *,
    user_id: UUID,
) -> int:
    """Count read later articles - uses partial index."""
    stmt = select(func.count(UserEntry.id)).filter(
        UserEntry.user_id == user_id,
        UserEntry.is_saved,
    )

    result = await db.execute(stmt)
    return result.scalar() or 0


async def count_today_articles(
    db: AsyncSession,
    *,
    user_id: UUID,
) -> int:
    """Count articles published today in user's feeds."""
    today_start = datetime.now(timezone.utc) - timedelta(hours=24)

    unread = _unread_articles_query(user_id=user_id).subquery()
    stmt = select(func.count(unread.c.id)).where(unread.c.published_at >= today_start)

    result = await db.execute(stmt)
    return result.scalar() or 0


async def count_total_unread_articles(
    db: AsyncSession,
    *,
    user_id: UUID,
) -> int:
    """
    Count total unread articles across all feeds.
    """
    # Total articles in subscribed feeds after last_read_cutoff (or all if cutoff is None)
    total_stmt = (
        select(func.count(FeedArticle.id))
        .join(FeedSubscription, FeedArticle.feed_id == FeedSubscription.feed_id)
        .filter(
            FeedSubscription.user_id == user_id,
            or_(
                FeedSubscription.last_read_cutoff.is_(None),
                FeedArticle.published_at > FeedSubscription.last_read_cutoff,
            ),
        )
    )

    # Articles explicitly marked as read
    read_stmt = select(func.count(UserEntry.id)).filter(
        UserEntry.user_id == user_id,
        UserEntry.is_read,
        UserEntry.feed_article_id.isnot(None),
    )

    total_result = await db.execute(total_stmt)
    read_result = await db.execute(read_stmt)

    total = total_result.scalar() or 0
    read = read_result.scalar() or 0

    return max(0, total - read)

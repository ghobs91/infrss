"""Reusable read-state subqueries for article list and count queries.

Materialsing the user's read set as small ``NOT IN`` subqueries lets PostgreSQL hash
them once per statement. The previous shape - an outer join on
``UserEntry.content_id = FeedArticle.content_id OR UserEntry.feed_article_id = FeedArticle.id``
- cannot use any index, so the planner fell back to comparing every article against
every user entry (500k articles x 843 entries measured at ~19s for a single sidebar
count query).
"""

from uuid import UUID

from sqlalchemy import Select, select

from app.models.article import UserEntry


def read_article_ids_subquery(user_id: UUID) -> Select:
    """Feed article ids the user explicitly marked read.

    ``feed_article_id`` is only populated for entries written against a specific feed
    article, hence the ``IS NOT NULL`` guard so the subquery can never yield a NULL
    that would poison a ``NOT IN`` comparison.
    """
    return select(UserEntry.feed_article_id).where(
        UserEntry.user_id == user_id,
        UserEntry.is_read.is_(True),
        UserEntry.feed_article_id.is_not(None),
    )


def read_content_ids_subquery(user_id: UUID) -> Select:
    """Article content ids the user explicitly marked read."""
    return select(UserEntry.content_id).where(
        UserEntry.user_id == user_id,
        UserEntry.is_read.is_(True),
        UserEntry.content_id.is_not(None),
    )

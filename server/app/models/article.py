"""Article and content models - pure SQLAlchemy."""

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as SQLUUID
from sqlalchemy.orm import deferred, relationship
from sqlalchemy.sql import func

from app.db.base_class import Base
from app.models.enums import ArticlePriority


class ArticleContent(Base):
    """Shared content table for both RSS articles and clipped articles."""

    __tablename__ = "article_contents"

    id = Column(SQLUUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    content_hash = Column(String(64), nullable=False, unique=True, index=True)
    title = Column(Text, nullable=False)
    link = Column(Text, nullable=True)
    # Large body fields are deferred so list queries do not transfer them unless needed.
    description = deferred(Column(Text, nullable=True), group="content_details")
    content = deferred(Column(Text, nullable=True), group="content_details")
    author = Column(Text, nullable=True)
    image_url = Column(Text, nullable=True)
    tags = Column(ARRAY(Text), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Full text scraped from `link` when the feed only supplied a teaser. Keyed by content_hash
    # (the article URL), so one scrape serves every user who opens the same article.
    extracted_content = deferred(Column(Text, nullable=True), group="content_details")
    # When extraction last ran — set even when it produced nothing usable, so a failed or
    # paywalled article isn't re-scraped on every open.
    extracted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    feed_articles = relationship("FeedArticle", back_populates="content", cascade="all, delete-orphan")
    user_entries = relationship("UserEntry", back_populates="content", cascade="all, delete-orphan")
    layman_summary = relationship(
        "ArticleLaymanSummary", back_populates="content", uselist=False, cascade="all, delete-orphan"
    )


class FeedArticle(Base):
    """Feed articles table - links feeds to content."""

    __tablename__ = "feed_articles"

    id = Column(SQLUUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    feed_id = Column(
        SQLUUID(as_uuid=True),
        ForeignKey("feeds.id", ondelete="CASCADE"),
        nullable=False,
    )
    content_id = Column(
        SQLUUID(as_uuid=True),
        ForeignKey("article_contents.id", ondelete="CASCADE"),
        nullable=False,
    )
    guid_hash = Column(String(64), nullable=False)
    published_at = Column(DateTime(timezone=True), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    feed = relationship("Feed", back_populates="articles")
    content = relationship("ArticleContent", back_populates="feed_articles")
    user_entries = relationship("UserEntry", back_populates="feed_article", cascade="all, delete-orphan")

    __table_args__ = (UniqueConstraint("feed_id", "guid_hash", name="uq_feed_articles_feed_guid_hash"),)


class UserEntry(Base):
    """Unified table for all user-article interactions (feed articles and clipped articles)."""

    __tablename__ = "user_entries"

    id = Column(SQLUUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    user_id = Column(
        SQLUUID(as_uuid=True),
        ForeignKey("profiles.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Either content_id or feed_article_id must be present
    content_id = Column(
        SQLUUID(as_uuid=True),
        ForeignKey("article_contents.id", ondelete="CASCADE"),
        nullable=True,
    )
    feed_article_id = Column(
        SQLUUID(as_uuid=True),
        ForeignKey("feed_articles.id", ondelete="CASCADE"),
        nullable=True,
    )

    # State flags
    is_read = Column(Boolean, nullable=False, server_default="false")
    is_saved = Column(Boolean, nullable=False, server_default="false")
    priority = Column(
        SQLEnum(ArticlePriority, name="articlepriority"),
        nullable=False,
        server_default="LOW",
    )

    # Metadata
    user_note = Column(Text, nullable=True)
    read_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    user = relationship("Profile", back_populates="entries")
    content = relationship("ArticleContent", back_populates="user_entries")
    feed_article = relationship("FeedArticle", back_populates="user_entries")

    __table_args__ = (
        UniqueConstraint("user_id", "content_id", name="uq_user_entry_content"),
        # Covers the feed_article_id FK, which has no index: read-state lookups by
        # article id and ON DELETE CASCADE cleanup both scanned all user_entries.
        Index(
            "idx_user_entries_user_article",
            "user_id",
            "feed_article_id",
            postgresql_where=text("feed_article_id IS NOT NULL"),
        ),
    )


class ArticleLaymanSummary(Base):
    """Plain-language translation of a primary-source document, shared across users.

    Keyed by ``content_id`` (the shared ``article_contents`` row) so one generated summary serves
    every user who reads the same document.
    """

    __tablename__ = "article_layman_summaries"

    id = Column(SQLUUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    content_id = Column(
        SQLUUID(as_uuid=True),
        ForeignKey("article_contents.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    headline = Column(Text, nullable=False)
    what_happened = Column(JSONB, nullable=False)
    key_impact = Column(Text, nullable=False)
    model_identifier = Column(Text, nullable=False)
    generated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    content = relationship("ArticleContent", back_populates="layman_summary")

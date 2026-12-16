import type { Article } from "@infrss/shared"
import { formatDistanceToNow, parseISO } from "date-fns"
import { FeedIcon } from "@/components/features/feeds/FeedIcon"
import { Skeleton } from "@/components/ui/skeleton"
import { PrimarySourceBadge } from "./PrimarySourceBadge"
import Link from "next/link"

interface ArticleHeaderProps {
    article: Article
    currentReadTime: number | null
    shouldShowFeedBadge: boolean
    isMobile: boolean
    isRecentlyReadMode: boolean
    toolbar?: React.ReactNode
    /** True while the title is being translated (or article is loading). */
    isBusy?: boolean
}

export function ArticleHeader({
    article,
    currentReadTime,
    shouldShowFeedBadge,
    isMobile,
    isRecentlyReadMode,
    toolbar,
    isBusy = false,
}: ArticleHeaderProps) {
    const publishedAtString = article.published_at
    const readAtString = article.read_at

    const publishedAtDisplay = publishedAtString
        ? isRecentlyReadMode && readAtString
            ? `Read ${formatDistanceToNow(parseISO(readAtString), { addSuffix: true })}`
            : formatDistanceToNow(parseISO(publishedAtString), {
                  addSuffix: true,
              })
        : "Date unknown"

    return (
        <div className="space-y-4 not-prose">
            {/* Feed Link Badge - Show when not in feed-specific view */}
            {shouldShowFeedBadge && article.article_type !== "clipped" && (
                <div className="flex items-center gap-2 flex-wrap">
                    <Link
                        href={`/feeds/${article.feed_id}/articles`}
                        className="inline-flex items-center gap-2 px-3 py-2 rounded-md hover:bg-muted transition-colors duration-200 group"
                    >
                        <FeedIcon
                            feed={{
                                title: article.feed_title,
                                image_url: article.feed_icon,
                            }}
                            className="h-4 w-4 shrink-0 rounded"
                        />
                        <span className="text-xs font-medium tracking-wider uppercase text-muted-foreground group-hover:text-foreground transition-colors duration-200 truncate max-w-[200px]">
                            {article.feed_title}
                        </span>
                    </Link>
                </div>
            )}

            {article.feed_is_primary && (
                <div className="flex items-center gap-2">
                    <PrimarySourceBadge />
                </div>
            )}

            {isBusy ? (
                <div className="space-y-2">
                    <Skeleton className="h-7 w-full sm:h-8 md:h-9" />
                    <Skeleton className="h-7 w-2/3 sm:h-8 md:h-9" />
                </div>
            ) : (
                /* Scaled down a step per breakpoint: at 2.25rem a typical headline wrapped to
                   9 lines on a 393px phone. Hyphenation is disabled because the prose rules
                   would otherwise split headline words ("Circu-lar"). */
                <h1 className="hyphens-none! text-2xl font-bold leading-tight tracking-tight text-foreground sm:text-3xl md:text-4xl">
                    {article.title}
                </h1>
            )}

            {/* Article Meta */}
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between border-b border-border pb-6 gap-4">
                <div className="flex flex-wrap items-center gap-x-3 gap-y-2 text-sm text-muted-foreground font-mono">
                    {article.author && (
                        <>
                            <span className="text-foreground font-medium wrap-break-word">
                                {article.author}
                            </span>
                            <span className="hidden sm:inline">/</span>
                        </>
                    )}
                    <span className="whitespace-nowrap">
                        {publishedAtDisplay}
                    </span>
                    {currentReadTime && (
                        <>
                            <span className="hidden sm:inline">/</span>
                            <span className="whitespace-nowrap">
                                {currentReadTime} min read
                            </span>
                        </>
                    )}
                </div>

                {/* Desktop Article Toolbar */}
                {!isMobile && toolbar}
            </div>
        </div>
    )
}

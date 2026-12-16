import { FeedIcon } from '@components/ui/feed-icon';
import { Text } from '@components/ui/text';
import { useIsDarkMode } from '@hooks/useIsDarkMode';
import { Article } from '@infrss/shared';
import { COLORS } from '@lib/constants/colors';
import { stripHtml } from '@lib/utils/html';
import { useRouter } from 'expo-router';
import { Pressable, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

interface ArticleHeaderProps {
  article: Article;
  isClipped: boolean;
  feedId?: string;
  displayFaviconUrl?: string;
  fallbackComponent: React.FC<{ size?: number; className?: string }>;
  displaySource: string;
  displayDate: string;
  readTime: string;
}

export function ArticleHeader({
  article,
  isClipped,
  feedId,
  displayFaviconUrl,
  fallbackComponent: FallbackIcon,
  displaySource,
  displayDate,
  readTime,
}: ArticleHeaderProps) {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const isDark = useIsDarkMode();
  const colors = COLORS[isDark ? 'dark' : 'light'];

  return (
    <View
      className="mx-6 mb-6 border-b pb-6"
      style={{
        marginTop: article.image_url ? 24 : insets.top + 80,
        borderBottomColor: colors.divider,
      }}>
      {/* Source */}
      <View className="mb-2 gap-2">
        {!isClipped && feedId ? (
          <Pressable
            onPress={() => {
              // Same stack as the reader, so the feed profile gets a real back button.
              router.push(`/(protected)/feed/${feedId}` as any);
            }}
            style={{
              flexDirection: 'row',
              alignItems: 'center',
              gap: 8,
              paddingVertical: 4,
            }}
            hitSlop={{ top: 10, bottom: 10, left: 10, right: 10 }}>
            <FeedIcon
              url={displayFaviconUrl}
              fallbackComponent={FallbackIcon}
              size={16}
              borderRadius={2}
            />
            <Text size="sm" fontFamily="geist" className="text-grey uppercase tracking-wide">
              {displaySource || 'Unknown Source'}
            </Text>
          </Pressable>
        ) : (
          <View className="flex-row items-center gap-2">
            <FeedIcon
              url={displayFaviconUrl}
              fallbackComponent={FallbackIcon}
              size={16}
              borderRadius={2}
            />
            <Text size="sm" fontFamily="geist" className="text-grey uppercase tracking-wide">
              {displaySource || 'Unknown Source'}
            </Text>
          </View>
        )}
      </View>

      {/* Title */}
      <Text
        size="lg"
        fontFamily="geist-bold"
        className="text-primary-foreground mb-3"
        style={{ letterSpacing: -1.2, fontSize: 30, lineHeight: 38 }}>
        {stripHtml(article.title)}
      </Text>

      {/* Note for clipped articles — plain text, matching how the article cards render it. */}
      {isClipped && article.user_note && (
        <Text size="sm" fontFamily="geist" className="text-grey mb-3 leading-relaxed">
          {article.user_note}
        </Text>
      )}

      {/* Metadata */}
      <View className="flex-row flex-wrap items-center gap-2">
        {article.author && !isClipped && (
          <>
            <Text size="sm" fontFamily="geist" className="text-grey flex-shrink" numberOfLines={1}>
              By {article.author}
            </Text>
            <Text size="sm" fontFamily="geist" className="text-grey">
              /
            </Text>
          </>
        )}
        <Text size="sm" fontFamily="geist" className="text-grey flex-shrink" numberOfLines={1}>
          {displayDate}
        </Text>
        {readTime && (
          <Text size="sm" fontFamily="geist" className="text-grey">
            /
          </Text>
        )}
        {readTime && (
          <Text size="sm" fontFamily="geist" className="text-grey flex-shrink" numberOfLines={1}>
            {readTime}
          </Text>
        )}
      </View>
    </View>
  );
}

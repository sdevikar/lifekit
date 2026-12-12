"use client";

import { useEffect, useRef } from "react";
import { FeedCardView } from "@/components/feed/FeedCardView";
import { ThemeToggle } from "@/components/ThemeToggle";
import { useFeed } from "@/hooks/useFeed";

export default function FeedPage() {
  const {
    book,
    cards,
    total,
    loading,
    error,
    prevCursor,
    nextCursor,
    loadMore,
    loadEarlier,
    react,
  } = useFeed();
  const sentinelRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const sentinel = sentinelRef.current;
    if (!sentinel || nextCursor === null) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting) loadMore();
      },
      { rootMargin: "600px" },
    );
    observer.observe(sentinel);
    return () => observer.disconnect();
  }, [nextCursor, loadMore]);

  if (loading) {
    return (
      <div className="lk-shell py-8">
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-lk-muted/20 rounded-md w-1/3" />
          <div className="h-32 bg-lk-muted/20 rounded-lg w-full" />
          <div className="h-32 bg-lk-muted/20 rounded-lg w-full" />
        </div>
      </div>
    );
  }

  if (error && cards.length === 0) {
    return (
      <div className="lk-shell py-12">
        <div className="lk-card border-lk-primary/30">
          <p className="text-sm text-lk-primary font-medium">
            Failed to load the feed: {error}
          </p>
          <button
            className="lk-btn lk-btn-sm mt-3"
            onClick={() => window.location.reload()}
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="lk-shell">
      <header className="flex items-start justify-between gap-4 pt-6 pb-5">
        <div>
          <h1 className="text-xl sm:text-2xl font-normal tracking-tight text-balance text-lk-fg">
            {book ? book.title : "LifeKit"}
          </h1>
          <p className="mt-1 text-xs text-lk-muted">
            {total === 1 ? "1 card" : `${total} cards`}
          </p>
        </div>
        <ThemeToggle />
      </header>

      {error && cards.length > 0 && (
        <p role="alert" className="pb-3 text-sm text-lk-primary">
          {error}
        </p>
      )}

      {cards.length === 0 ? (
        <p className="py-12 text-sm text-lk-muted">
          No cards yet. Run <code className="font-mono">lifekit ingest &lt;file&gt;</code>.
        </p>
      ) : (
        <>
          {prevCursor !== null && (
            <div className="mb-5 flex justify-center">
              <button
                type="button"
                className="lk-btn lk-btn-ghost lk-btn-sm"
                onClick={loadEarlier}
              >
                Show earlier cards
              </button>
            </div>
          )}

          <div className="space-y-5">
            {cards.map((card) => (
              <FeedCardView key={card.id} card={card} onReact={react} />
            ))}
          </div>

          <div ref={sentinelRef} className="h-1" aria-hidden="true" />
        </>
      )}
    </div>
  );
}

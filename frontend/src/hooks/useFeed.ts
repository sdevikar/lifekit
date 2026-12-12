import { useCallback, useEffect, useRef, useState } from "react";
import {
  FeedBook,
  FeedCard,
  FeedPage,
  Reaction,
  apiGet,
  apiPut,
} from "@/types/api";

function feedUrl(params: Record<string, string | number | undefined>) {
  const query = Object.entries(params)
    .filter(([, value]) => value !== undefined)
    .map(([key, value]) => `${key}=${encodeURIComponent(String(value))}`)
    .join("&");
  return query ? `/api/feed?${query}` : "/api/feed";
}

export function useFeed(bookId?: string) {
  const [book, setBook] = useState<FeedBook | null>(null);
  const [cards, setCards] = useState<FeedCard[]>([]);
  const [total, setTotal] = useState(0);
  const [prevCursor, setPrevCursor] = useState<number | null>(null);
  const [nextCursor, setNextCursor] = useState<number | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const cardsRef = useRef<FeedCard[]>([]);
  const loadingMore = useRef(false);
  const loadingEarlier = useRef(false);

  useEffect(() => {
    cardsRef.current = cards;
  }, [cards]);

  useEffect(() => {
    let cancelled = false;
    apiGet<FeedPage>(feedUrl({ book_id: bookId }))
      .then((page) => {
        if (cancelled) return;
        setBook(page.book);
        setCards(page.cards);
        setTotal(page.total);
        setPrevCursor(page.prev_cursor);
        setNextCursor(page.next_cursor);
        setError(null);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load feed");
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [bookId]);

  const loadMore = useCallback(async () => {
    if (loadingMore.current || nextCursor === null) return;
    loadingMore.current = true;
    try {
      const page = await apiGet<FeedPage>(
        feedUrl({ book_id: bookId, after: nextCursor }),
      );
      setCards((prev) => [...prev, ...page.cards]);
      setNextCursor(page.next_cursor);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load more cards");
    } finally {
      loadingMore.current = false;
    }
  }, [bookId, nextCursor]);

  const loadEarlier = useCallback(async () => {
    if (loadingEarlier.current || prevCursor === null) return;
    loadingEarlier.current = true;
    const heightBefore = document.documentElement.scrollHeight;
    try {
      const page = await apiGet<FeedPage>(
        feedUrl({ book_id: bookId, before: prevCursor }),
      );
      setCards((prev) => [...page.cards, ...prev]);
      setPrevCursor(page.prev_cursor);
      requestAnimationFrame(() => {
        const added = document.documentElement.scrollHeight - heightBefore;
        window.scrollTo(0, window.scrollY + added);
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load earlier cards");
    } finally {
      loadingEarlier.current = false;
    }
  }, [bookId, prevCursor]);

  const react = useCallback(async (id: string, value: Reaction) => {
    const previous =
      cardsRef.current.find((card) => card.id === id)?.reaction ?? null;
    setCards((prev) =>
      prev.map((card) => (card.id === id ? { ...card, reaction: value } : card)),
    );
    try {
      await apiPut(`/api/cards/${encodeURIComponent(id)}/reaction`, { value });
      setError(null);
    } catch (err) {
      setCards((prev) =>
        prev.map((card) =>
          card.id === id ? { ...card, reaction: previous } : card,
        ),
      );
      setError(err instanceof Error ? err.message : "Failed to save your reaction");
    }
  }, []);

  return {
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
  };
}

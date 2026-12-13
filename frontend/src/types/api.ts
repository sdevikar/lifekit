// Type definitions for the feed API contract.
// Source: openspec/changes/feed-v1/specs/card-feed/spec.md

export interface FeedBook {
  id: string;
  title: string;
}

export type Reaction = "like" | "dislike" | null;

export interface Comment {
  id: number;
  role: "user" | "coach";
  text: string;
  reaction: Reaction;
  created_at: string;
}

export interface FeedCard {
  id: string;
  type: string;
  title: string;
  card_ui: string;
  position: number;
  reaction: Reaction;
  comment_hint: string;
  comment_count: number;
  recent: Comment[];
  answered: boolean;
}

export interface FeedPage {
  book: FeedBook | null;
  total: number;
  cards: FeedCard[];
  prev_cursor: number | null;
  next_cursor: number | null;
}

export interface ConversationListItem {
  id: string;
  title: string;
  updated_at: string;
}

export interface ConversationDetail {
  id: string;
  title: string;
  book_id: string;
  seed_kind: "card" | "composer";
  seed_ref: string | null;
}

export interface Message {
  role: "user" | "coach";
  text: string;
  created_at: string;
}

export interface ConversationResponse {
  conversation: ConversationDetail;
  messages: Message[];
}

export interface ApiOk {
  ok: true;
}

export interface ApiError {
  ok: false;
  error: string;
}

// Request types
export interface CreateConversationRequest {
  seed_kind: "card" | "composer";
  seed_ref?: string;
  title?: string;
}

export interface SendMessageRequest {
  text: string;
}

// Helper: fetch wrapper with error handling
export async function apiGet<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function apiPost<T>(
  url: string,
  body: unknown,
  init?: { signal?: AbortSignal },
): Promise<T> {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal: init?.signal,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function apiPut<T>(
  url: string,
  body: unknown,
  init?: { signal?: AbortSignal },
): Promise<T> {
  const res = await fetch(url, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal: init?.signal,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function apiPatch<T>(url: string, body: unknown): Promise<T> {
  const res = await fetch(url, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function apiDelete(url: string): Promise<void> {
  const res = await fetch(url, { method: "DELETE" });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error || `HTTP ${res.status}`);
  }
}
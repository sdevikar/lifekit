import { useCallback, useState } from "react";
import { Comment, Reaction, apiGet, apiPut } from "@/types/api";

interface InitialComments {
  comment_count: number;
  recent: Comment[];
  answered: boolean;
}

interface StreamEvent {
  comment?: Comment;
  delta?: string;
  done?: boolean;
  reply?: Comment;
  error?: string;
}

function tempId() {
  return -Date.now();
}

/** Read one SSE reply stream into the coach bubble with `id`. */
async function readReply(
  body: ReadableStream<Uint8Array>,
  id: number,
  onComment: (comment: Comment) => void,
  apply: (update: (prev: Comment[]) => Comment[]) => void,
  onFailed: () => void,
  onReply: () => void,
) {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let finished = false;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";
    for (const line of lines) {
      const trimmed = line.trim();
      if (!trimmed.startsWith("data:")) continue;
      let event: StreamEvent;
      try {
        event = JSON.parse(trimmed.slice(5).trim());
      } catch {
        continue;
      }
      if (event.comment) {
        onComment(event.comment);
      } else if (event.delta) {
        const delta = event.delta;
        apply((prev) =>
          prev.map((m) => (m.id === id ? { ...m, text: m.text + delta } : m)),
        );
      } else if (event.reply) {
        apply((prev) => prev.map((m) => (m.id === id ? event.reply! : m)));
        onReply();
        finished = true;
      } else if (event.error) {
        apply((prev) => prev.filter((m) => m.id !== id));
        onFailed();
        finished = true;
      }
    }
  }
  return finished;
}

export function useComments(cardId: string, initial: InitialComments) {
  const [messages, setMessages] = useState<Comment[]>(initial.recent);
  const [count, setCount] = useState(initial.comment_count);
  const [answered, setAnswered] = useState(initial.answered);
  const [expanded, setExpanded] = useState(false);
  const [streaming, setStreaming] = useState(false);
  const [replyFailed, setReplyFailed] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const url = `/api/cards/${encodeURIComponent(cardId)}/comments`;

  const expand = useCallback(async () => {
    try {
      const data = await apiGet<{ messages: Comment[] }>(url);
      setMessages(data.messages);
      setCount(data.messages.length);
      setExpanded(true);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load comments");
    }
  }, [url]);

  const addFailed = useCallback(() => {
    setReplyFailed(true);
    setStreaming(false);
  }, []);

  const post = useCallback(
    async (text: string, onStored: () => void) => {
      setStreaming(true);
      setReplyFailed(false);
      setError(null);
      const pending = tempId();
      const coach = tempId() - 1;
      setMessages((prev) => [
        ...prev,
        { id: pending, role: "user", text, reaction: null, created_at: new Date().toISOString() },
      ]);
      try {
        const res = await fetch(url, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text }),
        });
        if (!res.ok || !res.body) {
          const err = await res.json().catch(() => ({ error: res.statusText }));
          throw new Error(err.error || `HTTP ${res.status}`);
        }
        const streamingFinished = await readReply(
          res.body,
          coach,
          (comment) => {
            setMessages((prev) => [
              ...prev.map((m) => (m.id === pending ? comment : m)),
              { id: coach, role: "coach", text: "", reaction: null, created_at: "" },
            ]);
            setCount((n) => n + 1);
            setAnswered(true);
            onStored();
          },
          setMessages,
          addFailed,
          () => setCount((n) => n + 1),
        );
        setStreaming(false);
        if (!streamingFinished) {
          setMessages((prev) => prev.filter((m) => m.id !== coach));
          addFailed();
        }
      } catch (err) {
        setMessages((prev) => prev.filter((m) => m.id !== pending && m.id !== coach));
        setError(err instanceof Error ? err.message : "Failed to post your comment");
        setStreaming(false);
        throw err;
      }
    },
    [url, addFailed],
  );

  const retry = useCallback(async () => {
    setStreaming(true);
    setReplyFailed(false);
    setError(null);
    const coach = tempId();
    setMessages((prev) => [
      ...prev,
      { id: coach, role: "coach", text: "", reaction: null, created_at: "" },
    ]);
    try {
      const res = await fetch(`${url}/retry`, { method: "POST" });
      if (!res.ok || !res.body) {
        throw new Error(`HTTP ${res.status}`);
      }
      const finished = await readReply(
        res.body,
        coach,
        () => {},
        setMessages,
        addFailed,
        () => setCount((n) => n + 1),
      );
      setStreaming(false);
      if (!finished) {
        setMessages((prev) => prev.filter((m) => m.id !== coach));
        addFailed();
      }
    } catch (err) {
      setMessages((prev) => prev.filter((m) => m.id !== coach));
      setError(err instanceof Error ? err.message : "Failed to retry the reply");
      setStreaming(false);
    }
  }, [url, addFailed]);

  const react = useCallback(
    async (messageId: number, value: Reaction) => {
      const previous =
        messages.find((m) => m.id === messageId)?.reaction ?? null;
      setMessages((prev) =>
        prev.map((m) => (m.id === messageId ? { ...m, reaction: value } : m)),
      );
      try {
        await apiPut(`/api/messages/${messageId}/reaction`, { value });
        setError(null);
      } catch (err) {
        setMessages((prev) =>
          prev.map((m) =>
            m.id === messageId ? { ...m, reaction: previous } : m,
          ),
        );
        setError(err instanceof Error ? err.message : "Failed to save your reaction");
      }
    },
    [messages],
  );

  return {
    messages,
    count,
    answered,
    expanded,
    streaming,
    replyFailed,
    error,
    expand,
    post,
    retry,
    react,
  };
}

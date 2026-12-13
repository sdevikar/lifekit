import { Renderer } from "@openuidev/react-lang";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { library as openuiLibrary } from "@/lib/openui";
import { useComments } from "@/hooks/useComments";
import { FeedCard } from "@/types/api";
import { CommentBox } from "./CommentBox";
import { ReactionBar } from "./ReactionBar";

interface CommentThreadProps {
  card: FeedCard;
  thread: ReturnType<typeof useComments>;
}

export function CommentThread({ card, thread }: CommentThreadProps) {
  const { messages, count, expanded, streaming, replyFailed, error } = thread;

  return (
    <div className="mt-3 space-y-3 border-t border-lk-border pt-3">
      {count > messages.length && !expanded && (
        <button
          type="button"
          className="text-xs text-lk-muted underline-offset-2 hover:underline"
          onClick={thread.expand}
        >
          View all {count} comments
        </button>
      )}

      {messages.map((message) =>
        message.role === "user" ? (
          <div key={message.id} className="lk-prose text-sm leading-relaxed">
            <Markdown remarkPlugins={[remarkGfm]}>{message.text}</Markdown>
          </div>
        ) : (
          <div
            key={message.id}
            className="rounded-md border border-lk-border bg-lk-bg/50 px-3 py-2"
          >
            <div className="mb-1 text-xs font-medium text-lk-secondary">Coach</div>
            {message.text === "" ? (
              <p role="status" className="text-sm text-lk-muted">
                Coach is writing…
              </p>
            ) : message.text.trim().startsWith("root") ? (
              <Renderer response={message.text} library={openuiLibrary} />
            ) : (
              <div className="lk-prose text-sm leading-relaxed">
                <Markdown remarkPlugins={[remarkGfm]}>{message.text}</Markdown>
              </div>
            )}
            {message.id > 0 && (
              <ReactionBar
                value={message.reaction}
                onChange={(value) => thread.react(message.id, value)}
              />
            )}
          </div>
        ),
      )}

      {replyFailed && (
        <p role="alert" className="text-sm text-lk-primary">
          The coach could not reply.{" "}
          <button
            type="button"
            className="underline underline-offset-2"
            onClick={thread.retry}
          >
            Retry
          </button>
        </p>
      )}

      {error && (
        <p role="alert" className="text-sm text-lk-primary">
          {error}
        </p>
      )}

      <CommentBox
        hint={card.comment_hint}
        disabled={streaming}
        onSubmit={thread.post}
      />
    </div>
  );
}

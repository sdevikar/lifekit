import { createLibrary, defineComponent } from "@openuidev/react-lang";
import { createContext, useContext, type ReactNode } from "react";
import { z } from "zod/v4";
import { Quote, QuoteView, TextContent } from "./openuiShared";

export const CardContext = createContext<{ answered: boolean }>({
  answered: false,
});

const BADGES: Record<string, string> = {
  insight: "Insight",
  practice: "Practice",
  habit: "Habit",
  reflect: "Reflect",
  question: "Question",
};

// Lucide path data (ISC), inlined: five icons do not justify a dependency.
const TYPE_ICONS: Record<string, ReactNode> = {
  insight: (
    <>
      <path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5" />
      <path d="M9 18h6" />
      <path d="M10 22h4" />
    </>
  ),
  practice: (
    <>
      <path d="m3 17 2 2 4-4" />
      <path d="m3 7 2 2 4-4" />
      <path d="M13 6h8" />
      <path d="M13 12h8" />
      <path d="M13 18h8" />
    </>
  ),
  habit: (
    <>
      <path d="m17 2 4 4-4 4" />
      <path d="M3 11v-1a4 4 0 0 1 4-4h14" />
      <path d="m7 22-4-4 4-4" />
      <path d="M21 13v1a4 4 0 0 1-4 4H3" />
    </>
  ),
  reflect: (
    <>
      <path d="M12 20h9" />
      <path d="M16.376 3.622a1 1 0 0 1 3.002 3.002L7.368 18.635a2 2 0 0 1-.855.506l-2.872.838a.5.5 0 0 1-.62-.62l.838-2.872a2 2 0 0 1 .506-.854z" />
    </>
  ),
  question: (
    <>
      <circle cx="12" cy="12" r="10" />
      <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3" />
      <path d="M12 17h.01" />
    </>
  ),
};

function TypeIcon({ type }: { type: string }) {
  const icon = TYPE_ICONS[type];
  if (!icon) return null;
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      width="12"
      height="12"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="shrink-0"
    >
      {icon}
    </svg>
  );
}

const FeedCard = defineComponent({
  name: "FeedCard",
  description: "A feed card. Root component; type sets the badge.",
  props: z.object({
    type: z.enum(["insight", "practice", "habit", "reflect", "question"]),
    children: z.array(z.any()).optional(),
  }),
  component: ({ props, renderNode }) => (
    <section className="lk-card">
      <span className="lk-badge mb-3 gap-1.5">
        <TypeIcon type={props.type} />
        {BADGES[props.type] ?? props.type}
      </span>
      <div className="mt-3 space-y-3">{renderNode(props.children ?? [])}</div>
    </section>
  ),
});

const SourceLabel = defineComponent({
  name: "SourceLabel",
  description: "The book or LifeKit label, plus the chapter locator.",
  props: z.object({
    label: z.string(),
    locator: z.string(),
  }),
  component: ({ props }) => (
    <div className="flex items-baseline gap-2 text-xs text-lk-muted">
      <span className="font-medium uppercase tracking-wider">{props.label}</span>
      {props.locator && <span className="text-lk-subtle">· {props.locator}</span>}
    </div>
  ),
});

const Steps = defineComponent({
  name: "Steps",
  description: "An ordered list of steps.",
  props: z.object({
    items: z.array(z.string()),
  }),
  component: ({ props }) => (
    <ol className="list-decimal pl-5 space-y-1 text-sm leading-relaxed">
      {props.items.map((item, i) => (
        <li key={i}>{item}</li>
      ))}
    </ol>
  ),
});

function AuthorAnswerView({
  text,
  quote,
  locator,
}: {
  text: string;
  quote: string;
  locator: string;
}) {
  const { answered } = useContext(CardContext);
  if (!answered) {
    return (
      <p className="text-xs text-lk-muted">
        Post your answer to see the author&apos;s answer.
      </p>
    );
  }
  return (
    <div className="space-y-2 border-t border-lk-border pt-3">
      <p className="text-sm leading-relaxed text-lk-fg">{text}</p>
      <QuoteView text={quote} locator={locator} />
    </div>
  );
}

const AuthorAnswer = defineComponent({
  name: "AuthorAnswer",
  description:
    "The author's answer to a question card. Hidden until the reader comments.",
  props: z.object({
    text: z.string(),
    quote: z.string(),
    locator: z.string(),
  }),
  component: ({ props }) => <AuthorAnswerView {...props} />,
});

export const cardLibrary = createLibrary({
  root: "FeedCard",
  components: [FeedCard, SourceLabel, TextContent, Quote, Steps, AuthorAnswer],
});

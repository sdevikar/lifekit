import { createLibrary, defineComponent } from "@openuidev/react-lang";
import { createContext, useContext } from "react";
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

const FeedCard = defineComponent({
  name: "FeedCard",
  description: "A feed card. Root component; type sets the badge.",
  props: z.object({
    type: z.enum(["insight", "practice", "habit", "reflect", "question"]),
    children: z.array(z.any()).optional(),
  }),
  component: ({ props, renderNode }) => (
    <section className="lk-card">
      <span className="lk-badge mb-3">{BADGES[props.type] ?? props.type}</span>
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

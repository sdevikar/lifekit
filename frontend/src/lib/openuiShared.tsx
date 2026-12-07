import { defineComponent } from "@openuidev/react-lang";
import Markdown from "react-markdown";
import remarkBreaks from "remark-breaks";
import remarkGfm from "remark-gfm";
import { z } from "zod/v4";

const SIZE_CLASSES: Record<string, string> = {
  small: "text-[13px] leading-relaxed",
  default: "text-sm leading-relaxed",
  large: "text-base leading-relaxed",
  "small-heavy": "text-[13px] leading-relaxed font-medium",
  "large-heavy": "text-lg leading-snug font-semibold",
};

export const TextContent = defineComponent({
  name: "TextContent",
  description:
    "Text block. ONE text string (use \\n for new lines). Supports markdown (bold, lists, paragraphs). Optional size: small/default/large/small-heavy/large-heavy.",
  props: z.object({
    text: z.string(),
    size: z
      .enum(["small", "default", "large", "small-heavy", "large-heavy"])
      .optional(),
  }),
  component: ({ props }) => (
    <div className={`${SIZE_CLASSES[props.size ?? "default"]} lk-prose`}>
      <Markdown remarkPlugins={[remarkGfm, remarkBreaks]}>
        {props.text.replace(/\\n/g, "\n")}
      </Markdown>
    </div>
  ),
});

export function QuoteView({ text, locator }: { text: string; locator: string }) {
  return (
    <blockquote className="border-l-2 border-lk-brand-clay pl-3.5 text-sm italic font-serif text-lk-subtle bg-lk-bg/60 py-2 rounded-r-sm">
      &ldquo;{text}&rdquo;
      <footer className="mt-1 text-xs not-italic text-lk-muted">{locator}</footer>
    </blockquote>
  );
}

export const Quote = defineComponent({
  name: "Quote",
  description:
    "A verbatim quote from the book, with a locator such as a chapter or page.",
  props: z.object({
    text: z.string(),
    locator: z.string(),
  }),
  component: ({ props }) => <QuoteView text={props.text} locator={props.locator} />,
});

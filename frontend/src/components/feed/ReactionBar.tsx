import { Reaction } from "@/types/api";

interface ReactionBarProps {
  value: Reaction;
  onChange: (value: Reaction) => void;
}

export function ReactionBar({ value, onChange }: ReactionBarProps) {
  return (
    <div className="mt-2 flex items-center gap-1">
      <ReactionButton
        label="Like this card"
        pressed={value === "like"}
        pressedClass="text-lk-brand-clay"
        onClick={() => onChange(value === "like" ? null : "like")}
      />
      <ReactionButton
        label="Not useful"
        pressed={value === "dislike"}
        pressedClass="text-lk-fg"
        flipped
        onClick={() => onChange(value === "dislike" ? null : "dislike")}
      />
    </div>
  );
}

function ReactionButton({
  label,
  pressed,
  pressedClass,
  flipped = false,
  onClick,
}: {
  label: string;
  pressed: boolean;
  pressedClass: string;
  flipped?: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      aria-pressed={pressed}
      aria-label={label}
      title={label}
      onClick={onClick}
      className={`lk-btn lk-btn-ghost lk-btn-sm px-2 ${
        pressed ? pressedClass : "text-lk-muted"
      }`}
    >
      <ThumbIcon filled={pressed} flipped={flipped} />
    </button>
  );
}

// One authored icon, flipped for "not useful" (no emoji, one stroke weight).
function ThumbIcon({ filled, flipped }: { filled: boolean; flipped: boolean }) {
  return (
    <svg
      width="15"
      height="15"
      viewBox="0 0 24 24"
      fill={filled ? "currentColor" : "none"}
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={flipped ? "-scale-y-100" : undefined}
    >
      <path d="M7 10v11H4a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1h3Z" />
      <path d="M7 10l4.6-7.2a1 1 0 0 1 1.8.6V8h5.5a2 2 0 0 1 2 2.3l-1.3 8a2 2 0 0 1-2 1.7H7" />
    </svg>
  );
}

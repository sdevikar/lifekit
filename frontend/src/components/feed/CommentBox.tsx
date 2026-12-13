import { useRef, useState } from "react";

interface CommentBoxProps {
  hint: string;
  disabled: boolean;
  onSubmit: (text: string, onStored: () => void) => Promise<void>;
}

export function CommentBox({ hint, disabled, onSubmit }: CommentBoxProps) {
  const ref = useRef<HTMLTextAreaElement>(null);
  const [text, setText] = useState("");

  const submit = async () => {
    const value = text.trim();
    if (!value || disabled) return;
    try {
      await onSubmit(value, () => {
        setText("");
        if (ref.current) ref.current.style.height = "auto";
      });
    } catch {
      // The hook keeps the text and shows the error above the box.
    }
  };

  return (
    <form
      className="mt-1"
      onSubmit={(event) => {
        event.preventDefault();
        submit();
      }}
    >
      <textarea
        ref={ref}
        value={text}
        rows={1}
        placeholder={hint}
        disabled={disabled}
        onChange={(event) => {
          setText(event.target.value);
          event.target.style.height = "auto";
          event.target.style.height = `${Math.min(event.target.scrollHeight, 260)}px`;
        }}
        onKeyDown={(event) => {
          if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
            event.preventDefault();
            submit();
          }
        }}
        className="lk-input w-full resize-none text-sm leading-relaxed"
      />
      <div className="mt-2 flex justify-end">
        <button
          type="submit"
          className="lk-btn lk-btn-sm"
          disabled={disabled || text.trim() === ""}
        >
          Comment
        </button>
      </div>
    </form>
  );
}

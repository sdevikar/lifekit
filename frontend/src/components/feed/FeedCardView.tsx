import { Renderer } from "@openuidev/react-lang";
import { CardContext, cardLibrary } from "@/lib/cardLibrary";
import { FeedCard, Reaction } from "@/types/api";
import { ReactionBar } from "./ReactionBar";

interface FeedCardViewProps {
  card: FeedCard;
  onReact: (id: string, value: Reaction) => void;
}

export function FeedCardView({ card, onReact }: FeedCardViewProps) {
  if (card.reaction === "dislike") {
    return (
      <article className="lk-card flex items-center justify-between gap-3 py-3!">
        <p className="text-sm text-lk-muted">Marked not useful</p>
        <div className="flex items-center gap-2 text-sm text-lk-muted">
          <span aria-hidden="true">·</span>
          <button
            type="button"
            className="lk-btn lk-btn-ghost lk-btn-sm"
            onClick={() => onReact(card.id, null)}
          >
            Undo
          </button>
        </div>
      </article>
    );
  }

  return (
    <article>
      <CardContext.Provider value={{ answered: false }}>
        <Renderer response={card.card_ui} library={cardLibrary} />
      </CardContext.Provider>
      <ReactionBar
        value={card.reaction}
        onChange={(value) => onReact(card.id, value)}
      />
    </article>
  );
}

import { defineComponent, createLibrary } from "@openuidev/react-lang";
import { openuiLibrary } from "@openuidev/react-ui";
import { z } from "zod/v4";
import { Quote, TextContent } from "./openuiShared";

// Pull a few chart components out of the built-in library so the coach can
// emit diagrams/charts when asked, without importing the whole 82-component
// catalog into the prompt.
const { BarChart, LineChart, PieChart, RadarChart } = openuiLibrary.components;

const Card = defineComponent({
  name: "Card",
  description: "Vertical container for a coach reply. Root component.",
  props: z.object({
    children: z.array(z.any()).optional(),
  }),
  component: ({ props, renderNode }) => (
    <div className="space-y-2">{renderNode(props.children ?? [])}</div>
  ),
});

export const library = createLibrary({
  root: "Card",
  components: [Card, TextContent, Quote, BarChart, LineChart, PieChart, RadarChart],
});

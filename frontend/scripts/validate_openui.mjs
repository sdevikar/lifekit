import { readFileSync } from "node:fs";
import { createParser } from "@openuidev/react-lang";

const data = JSON.parse(
  readFileSync(new URL("../../lifekit/cards/openui_card_schema.json", import.meta.url)),
);
const parser = createParser(data.schema, data.root);

let buffer = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => (buffer += chunk));
process.stdin.on("end", () => {
  for (const line of buffer.split("\n")) {
    if (!line.trim()) continue;
    const request = JSON.parse(line);
    const result = parser.parse(request.program);
    const errors = (result.meta.errors ?? []).map((error) => error.message);
    process.stdout.write(JSON.stringify({ id: request.id, errors }) + "\n");
  }
});

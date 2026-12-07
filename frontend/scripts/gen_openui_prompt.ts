import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { cardLibrary } from "../src/lib/cardLibrary";
import { library } from "../src/lib/openui";

const root = fileURLToPath(new URL("../..", import.meta.url));

// Hash the library sources so a test can catch a stale generated artifact.
const sourceFiles = [
  "frontend/src/lib/openui.tsx",
  "frontend/src/lib/openuiShared.tsx",
  "frontend/src/lib/cardLibrary.tsx",
];
const digest = createHash("sha256");
for (const file of sourceFiles) {
  digest.update(file);
  digest.update("\0");
  digest.update(readFileSync(join(root, file)));
  digest.update("\0");
}
const sourceHash = digest.digest("hex");

const prompt = library.prompt();
const out = `# @openui-source-hash: ${sourceHash}\n# Auto-generated from frontend/src/lib/openui.tsx. Do not edit by hand.\nOPENUI_SYSTEM_PROMPT = ${JSON.stringify(prompt)}\n`;
writeFileSync(join(root, "lifekit/serve/openui_prompt.py"), out);

const cardSchema = {
  source_hash: sourceHash,
  root: cardLibrary.root,
  schema: cardLibrary.toJSONSchema(),
};
writeFileSync(
  join(root, "lifekit/cards/openui_card_schema.json"),
  JSON.stringify(cardSchema, null, 2) + "\n",
);

console.log("written", prompt.length, "chars; hash", sourceHash);

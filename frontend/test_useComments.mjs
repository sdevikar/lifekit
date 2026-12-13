// One post must show exactly one user bubble and one coach bubble, before and
// after the reply streams in. Drives the real hook against a fake SSE body, so
// the check needs no model; the browser check against `lifekit ui` is task 2.4.
//
// Run: node --experimental-strip-types test_useComments.mjs
/* eslint-disable react-hooks/rules-of-hooks */
import assert from "node:assert";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const tick = () => new Promise((resolve) => setTimeout(resolve, 0));
const encoder = new TextEncoder();
const sse = (payload) => encoder.encode("data: " + JSON.stringify(payload) + "\n\n");

let slots = [];
let slot = 0;
const React = {
  useState: (init) => {
    const i = slot++;
    slots[i] = typeof init === "function" ? init() : init;
    return [
      slots[i],
      (value) => {
        slots[i] = typeof value === "function" ? value(slots[i]) : value;
      },
    ];
  },
  useCallback: (fn) => fn,
};

const dir = mkdtempSync(join(tmpdir(), "lk-comments-"));
writeFileSync(
  join(dir, "react.mjs"),
  "export const useState=(...a)=>globalThis.__React.useState(...a);\nexport const useCallback=(...a)=>globalThis.__React.useCallback(...a);\n",
);
writeFileSync(
  join(dir, "api.mjs"),
  "export const apiGet=async()=>({messages:[]});\nexport const apiPut=async()=>({});\n",
);

const src = readFileSync("src/hooks/useComments.ts", "utf8")
  .replace(/^import \{ useCallback, useState \} from "react";$/m, 'import { useCallback, useState } from "./react.mjs";')
  .replace(
    /^import \{ Comment, Reaction, apiGet, apiPut \} from "@\/types\/api";$/m,
    'import { apiGet, apiPut } from "./api.mjs";',
  );

const mod = join(dir, "useComments.ts");
writeFileSync(mod, src);
globalThis.__React = React;

const { useComments } = await import(pathToFileURL(mod).href);

function setup() {
  slots = [];
  slot = 0;
  const hook = useComments("c1", { comment_count: 0, recent: [], answered: false });
  return {
    hook,
    get messages() {
      return slots[0];
    },
    get count() {
      return slots[1];
    },
    get answered() {
      return slots[2];
    },
    get streaming() {
      return slots[4];
    },
    get replyFailed() {
      return slots[5];
    },
    get error() {
      return slots[6];
    },
  };
}

function streamedFetch() {
  let controller;
  const body = new ReadableStream({ start: (c) => (controller = c) });
  globalThis.fetch = async () => ({ ok: true, status: 200, body });
  return controller;
}

const user = (id, text) => ({ id, role: "user", text, reaction: null, created_at: "" });
const coach = (id, text) => ({ id, role: "coach", text, reaction: null, created_at: "" });

// 1. One user bubble and one coach bubble, through the whole stream.
{
  const ctrl = streamedFetch();
  const ui = setup();
  let stored = 0;
  const done = ui.hook.post("hello", () => stored++);

  await tick();
  assert.deepEqual(ui.messages.map((m) => m.role), ["user"]);

  ctrl.enqueue(sse({ comment: user(1, "hello") }));
  await tick();
  assert.deepEqual(ui.messages.map((m) => m.role), ["user", "coach"]);
  assert.equal(stored, 1, "the box clears only once the comment is stored");

  ctrl.enqueue(sse({ delta: "Hi" }));
  await tick();
  ctrl.enqueue(sse({ delta: " there" }));
  await tick();
  const coaches = ui.messages.filter((m) => m.role === "coach");
  assert.equal(coaches.length, 1, "one coach bubble while streaming");
  assert.equal(coaches[0].text, "Hi there");

  ctrl.enqueue(sse({ done: true, reply: coach(2, "Hi there") }));
  ctrl.close();
  await done;

  assert.deepEqual(ui.messages.map((m) => m.text), ["hello", "Hi there"]);
  assert.equal(ui.messages.filter((m) => m.role === "coach").length, 1);
  assert.equal(ui.count, 2);
  assert.equal(ui.answered, true);
  assert.equal(ui.streaming, false);
}

// 2. A failed reply keeps the comment and removes the empty coach bubble.
{
  const ctrl = streamedFetch();
  const ui = setup();
  let stored = 0;
  const done = ui.hook.post("my entry", () => stored++);

  ctrl.enqueue(sse({ comment: user(1, "my entry") }));
  await tick();
  ctrl.enqueue(sse({ error: "The coach could not reply." }));
  ctrl.close();
  await done;

  assert.deepEqual(ui.messages.map((m) => m.role), ["user"]);
  assert.equal(stored, 1);
  assert.equal(ui.replyFailed, true);
  assert.equal(ui.streaming, false);
}

// 3. A rejected post leaves no bubble and does not clear the box.
{
  globalThis.fetch = async () => ({
    ok: false,
    status: 413,
    json: async () => ({ error: "comment too long" }),
  });
  const ui = setup();
  let stored = 0;

  await ui.hook.post("x".repeat(8001), () => stored++).catch(() => undefined);

  assert.deepEqual(ui.messages, []);
  assert.equal(stored, 0);
  assert.equal(ui.error, "comment too long");
}

console.log("ok - useComments keeps one bubble per role and survives failures");

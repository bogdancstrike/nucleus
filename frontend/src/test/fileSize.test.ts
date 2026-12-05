import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, relative } from "node:path";

import { describe, expect, it } from "vitest";

import { SRC } from "@/test/sources";

/**
 * No file past 300 lines, counted as a reader meets them — comments and blank
 * lines included.
 *
 * ESLint's `max-lines` holds a module to 200 lines of *code* and a test file to
 * 400, and that stays the tighter rule for code. This one covers what it does
 * not see: the comments that made a 200-line module 330 lines long, the
 * stylesheets, the mocked API, the end-to-end specs and their helpers. A file a
 * reader has to scroll through three times is a file that holds more than one
 * thing; the fix is to name the things, not to raise the number.
 */

const LIMIT = 300;
const FRONTEND = join(SRC, "..");

/**
 * Past the limit on purpose, each for a reason that splitting would break.
 *
 * The serial e2e specs run their tests one at a time *because* they write the
 * same rows — one board's lane counts, one MinIO bucket, one import queue. Split
 * across files, the halves would run on two workers at once against those
 * rows, which is the flake the serial mode exists to prevent. Their helpers
 * have already moved to `<spec>.helpers.ts`; what is left is the tests.
 */
const EXEMPT: Record<string, string> = {
  "e2e/imports.spec.ts": "serial: every test drives the one import queue",
  "e2e/records-write.spec.ts": "serial: the board tests and the task page move the same lane counts",
  "e2e/files.spec.ts": "serial: every test writes to the one MinIO bucket",
};

/** Owned by another workstream, which sizes it itself. */
const ELSEWHERE = ["src/components/genui/"];

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return name === ".tmp" ? [] : files(path);
    return /\.(tsx?|css)$/.test(name) ? [path] : [];
  });
}

describe("file size", () => {
  const all = [...files(SRC), ...files(join(FRONTEND, "e2e"))]
    .map((path) => relative(FRONTEND, path))
    .filter((path) => !ELSEWHERE.some((prefix) => path.startsWith(prefix)));
  const lines = (path: string) => readFileSync(join(FRONTEND, path), "utf8").replace(/\n$/, "").split("\n").length;

  it("finds the files at all", () => {
    expect(all.length).toBeGreaterThan(1000);
  });

  it(`keeps every file within ${LIMIT} lines`, () => {
    const over = all.filter((path) => !(path in EXEMPT) && lines(path) > LIMIT).map((path) => `${path}: ${lines(path)}`);
    expect(over, "split these into named modules").toEqual([]);
  });

  it("drops an exemption once its file fits", () => {
    const stale = Object.keys(EXEMPT).filter((path) => !all.includes(path) || lines(path) <= LIMIT);
    expect(stale).toEqual([]);
  });
});

import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

import { describe, expect, it } from "vitest";

import { SRC } from "@/test/sources";

/**
 * Every folder documents itself in a docs.md: its purpose, its files, its
 * entry points and its neighbours (the backend does the same in
 * `tests/test_package_docs.py`).
 *
 * The docs.md sits beside the code it describes, so a reader who opens a
 * folder finds the map before the files — and a change that adds a file
 * fails here until the map names it, which is what keeps the map true.
 */

/** Owned by another workstream, which documents it itself. */
const EXEMPT = ["components/genui"];

const FRONTEND = join(SRC, "..");

function folders(dir = SRC): string[] {
  const rel = relative(SRC, dir);
  if (EXEMPT.some((path) => rel === path || rel.startsWith(`${path}/`))) return [];
  const below = readdirSync(dir).filter((name) => statSync(join(dir, name)).isDirectory());
  return [dir, ...below.flatMap((name) => folders(join(dir, name)))];
}

const label = (dir: string) => relative(FRONTEND, dir) || "frontend/";
const docsOf = (dir: string) => readFileSync(join(dir, "docs.md"), "utf8");

describe("every folder documents itself", () => {
  const all = folders();

  it("finds the folders at all", () => {
    expect(all.length).toBeGreaterThan(200);
  });

  it("has a docs.md in frontend/ and in every folder under src/", () => {
    const missing = [FRONTEND, ...all].filter((dir) => !existsSync(join(dir, "docs.md"))).map(label);
    expect(missing, "add a docs.md (purpose, files, entry points, neighbours) to these").toEqual([]);
  });

  it("opens each with a title and says something", () => {
    for (const dir of [FRONTEND, ...all]) {
      const text = docsOf(dir);
      expect(text.startsWith("# "), `${label(dir)}/docs.md should open with a '# ' title`).toBe(true);
      expect(text.split(/\s+/).length, `${label(dir)}/docs.md is too thin to tell a reader anything`).toBeGreaterThanOrEqual(25);
    }
  });

  it("names every source file of its folder, so a new file is not left off the map", () => {
    const unnamed: string[] = [];
    for (const dir of all) {
      const text = docsOf(dir);
      for (const name of readdirSync(dir)) {
        if (!/\.(tsx?|css)$/.test(name) || /\.test\.tsx?$/.test(name)) continue;
        if (!statSync(join(dir, name)).isFile()) continue;
        if (!text.includes(`\`${name}\``)) unnamed.push(`${label(dir)}/${name}`);
      }
    }
    expect(unnamed).toEqual([]);
  });
});

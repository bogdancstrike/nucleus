import { existsSync, readFileSync, readdirSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";

import { describe, expect, it } from "vitest";

import { SRC, shippedFiles } from "@/test/sources";

/**
 * Every lazily loaded screen carries the stylesheets its classes come from.
 *
 * Only the sheets in `styles/index.css` are on the page from the first paint;
 * every other area sheet (`knowledge.css`, `insights.css`, `workflows.css`, …)
 * arrives with whichever module imports it. Splitting a page into a folder
 * moved its JSX and left its `import "@/styles/…css"` behind three times —
 * Ask your documents, Insights and Automations then rendered as bare browser
 * buttons and run-together text, and every unit test still passed, because
 * jsdom does not care what a class looks like.
 *
 * So the rule is checked on the module graph: for each root a route loads
 * with `import()`, if anything it statically reaches uses an area sheet's
 * class prefix, the sheet is reached too.
 */

const STYLES = join(SRC, "styles");

/** The sheets loaded at boot, through `styles/index.css`. */
function bootSheets(): Set<string> {
  const index = readFileSync(join(STYLES, "index.css"), "utf8");
  return new Set([...index.matchAll(/@import\s+"\.\/([\w-]+\.css)"/g)].map((m) => m[1]!));
}

/**
 * A sheet's rules, with the parts it `@import`s read in: a long area sheet is
 * split into a folder of parts and keeps only the imports, and its classes are
 * still its own.
 */
function sheetText(path: string): string {
  const css = readFileSync(path, "utf8");
  return css.replace(/@import\s+"(\.\/[\w/-]+\.css)";/g, (_, part: string) => sheetText(resolve(dirname(path), part)));
}

/** Area sheet → the `nx-xx-` prefix most of its rules use. */
function areaPrefixes(): Map<string, string> {
  const boot = bootSheets();
  const counts = new Map<string, Map<string, number>>();
  for (const entry of readdirSync(STYLES)) {
    if (!entry.endsWith(".css") || boot.has(entry) || entry === "index.css") continue;
    const css = sheetText(join(STYLES, entry));
    const tally = new Map<string, number>();
    for (const match of css.matchAll(/\.(nx-[a-z]+-)/g)) {
      tally.set(match[1]!, (tally.get(match[1]!) ?? 0) + 1);
    }
    counts.set(entry, tally);
  }
  const out = new Map<string, string>();
  for (const [sheet, tally] of counts) {
    const [prefix, n] = [...tally].sort((a, b) => b[1] - a[1])[0] ?? [];
    if (!prefix || (n ?? 0) < 10) continue;
    // A prefix two sheets share says nothing about which one is needed.
    const shared = [...counts].some(([other, t]) => other !== sheet && (t.get(prefix) ?? 0) >= 10);
    if (!shared) out.set(sheet, prefix);
  }
  return out;
}

const EXTENSIONS = ["", ".ts", ".tsx", "/index.ts", "/index.tsx"];

function resolveImport(from: string, spec: string): string | null {
  let base: string;
  if (spec.startsWith("@/")) base = join(SRC, spec.slice(2));
  else if (spec.startsWith(".")) base = resolve(dirname(from), spec);
  else return null;
  for (const ext of EXTENSIONS) {
    const candidate = base + ext;
    if (existsSync(candidate) && (ext !== "" || /\.(tsx?|css)$/.test(candidate))) return candidate;
  }
  return null;
}

interface Module {
  statics: string[];
  dynamics: string[];
  source: string;
}

function graph(): Map<string, Module> {
  const modules = new Map<string, Module>();
  for (const path of shippedFiles(/\.tsx?$/)) {
    const source = readFileSync(path, "utf8");
    const statics: string[] = [];
    const dynamics: string[] = [];
    for (const m of source.matchAll(/(?:from|import)\s+"([^"]+)"/g)) {
      const target = resolveImport(path, m[1]!);
      if (target) statics.push(target);
    }
    for (const m of source.matchAll(/import\(\s*"([^"]+)"\s*\)/g)) {
      const target = resolveImport(path, m[1]!);
      if (target) dynamics.push(target);
    }
    modules.set(path, { statics, dynamics, source });
  }
  return modules;
}

function closure(root: string, modules: Map<string, Module>): Set<string> {
  const seen = new Set<string>();
  const stack = [root];
  while (stack.length) {
    const path = stack.pop()!;
    if (seen.has(path)) continue;
    seen.add(path);
    for (const next of modules.get(path)?.statics ?? []) stack.push(next);
  }
  return seen;
}

describe("area stylesheets", () => {
  const prefixes = areaPrefixes();
  const modules = graph();

  it("finds the area sheets and the lazy roots at all", () => {
    expect(prefixes.get("knowledge.css")).toBe("nx-kn-");
    expect(prefixes.get("insights.css")).toBe("nx-in-");
    expect(prefixes.get("workflows.css")).toBe("nx-wf-");
    const roots = new Set([...modules.values()].flatMap((m) => m.dynamics));
    expect(roots.size).toBeGreaterThan(40);
  });

  it("are reached by every lazy root that uses their classes", () => {
    const roots = new Set([...modules.values()].flatMap((m) => m.dynamics));
    const missing: string[] = [];
    for (const root of roots) {
      const reach = closure(root, modules);
      for (const [sheet, prefix] of prefixes) {
        const sheetPath = join(STYLES, sheet);
        if (reach.has(sheetPath)) continue;
        const user = [...reach].find((path) => path.endsWith(".tsx") && modules.get(path)?.source.includes(prefix));
        if (user) missing.push(`${relative(SRC, root)} uses ${prefix} (in ${relative(SRC, user)}) without ${sheet}`);
      }
    }
    expect(missing).toEqual([]);
  });
});

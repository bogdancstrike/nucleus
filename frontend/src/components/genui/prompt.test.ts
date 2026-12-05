import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

import { describe, expect, it } from "vitest";

import { GENUI_COMPONENTS } from "./library";
import { assistantUiPrompt } from "./prompt";

const FILE = resolve(__dirname, "../../../../backend/src/services/ai/assistant/openui_prompt.txt");

describe("the assistant's OpenUI prompt", () => {
  it("is the one committed for the backend (UPDATE_OPENUI_PROMPT=1 rewrites it)", () => {
    const prompt = assistantUiPrompt();
    if (process.env["UPDATE_OPENUI_PROMPT"]) writeFileSync(FILE, prompt);
    expect(readFileSync(FILE, "utf8")).toBe(prompt);
  });

  it("describes every component, in inline mode", () => {
    const prompt = assistantUiPrompt();
    expect(GENUI_COMPONENTS.length).toBeGreaterThanOrEqual(30);
    for (const name of GENUI_COMPONENTS) expect(prompt).toContain(`${name}(`);
    expect(prompt).toContain("openui-lang");
    expect(prompt).toContain("never invent data");
    // Every named type a signature uses is defined for the model.
    for (const type of ["Format", "Tone", "Series", "Item"]) expect(prompt).toContain(`- ${type}: `);
  });
});

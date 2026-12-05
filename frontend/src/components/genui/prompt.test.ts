import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

import { describe, expect, it } from "vitest";

import { GENUI_COMPONENTS } from "./library";
import { assistantUiPrompt } from "./prompt";

const DIR = resolve(__dirname, "../../../../backend/src/services/ai/assistant");
const FILES = { general: `${DIR}/openui_prompt.txt`, data: `${DIR}/openui_data_prompt.txt` } as const;

describe("the assistant's OpenUI prompt", () => {
  it.each(["general", "data"] as const)("the %s-mode prompt is the one committed for the backend (UPDATE_OPENUI_PROMPT=1 rewrites it)", (mode) => {
    const prompt = assistantUiPrompt(mode);
    if (process.env["UPDATE_OPENUI_PROMPT"]) writeFileSync(FILES[mode], prompt);
    expect(readFileSync(FILES[mode], "utf8")).toBe(prompt);
  });

  it("offers live Query() over the read tools only in Data mode", () => {
    const data = assistantUiPrompt("data");
    for (const tool of ["run_analysis", "list_records", "map_places"]) expect(data).toContain(tool);
    expect(data).toContain("Query(");
    expect(assistantUiPrompt("general")).not.toContain("run_analysis");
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

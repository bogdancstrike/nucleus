/**
 * The assistant's settings (§41): how it answers, the reader's own
 * instructions, rich answers, and how much history it keeps before
 * summarising. Saved as each changes, to the `assistant` preference section,
 * so they apply to every conversation — here, in the side panel and in Ask
 * your documents. Below them: the Data-mode tools to switch off, and the saved
 * prompts to change or delete.
 */
import { Drawer, Form, Input, Segmented, Select, Switch, Typography } from "antd";
import { useEffect, useState } from "react";

import { STYLE_LABELS, type AssistantSettings } from "@/api/assistantHarness";
import { usePreferences } from "@/settings/PreferencesProvider";

import { SavedPrompts } from "./SavedPrompts";
import { ToolSwitches } from "./ToolSwitches";

const BUDGETS = [4000, 8000, 16000, 32000] as const;

export function SettingsDrawer({ open, onClose, extra }: { open: boolean; onClose: () => void; extra?: React.ReactNode }) {
  const { preferences, save, saving } = usePreferences();
  const settings = preferences.assistant;
  const [instructions, setInstructions] = useState(settings.instructions);
  useEffect(() => setInstructions(settings.instructions), [settings.instructions]);
  const set = (patch: Partial<AssistantSettings>) => save({ assistant: patch });

  return (
    <Drawer open={open} onClose={onClose} title="Assistant settings" width={440} data-testid="assistant-settings"
      extra={<span className="nx-ai-muted" aria-live="polite">{saving ? "Saving…" : "Saved as you go"}</span>}>
      <Form layout="vertical">
        <Form.Item label="How it answers" extra="The tone and length of every answer.">
          <Select aria-label="Answer style" value={settings.style} onChange={(style) => set({ style })}
            options={Object.entries(STYLE_LABELS).map(([value, label]) => ({ value, label }))} />
        </Form.Item>
        <Form.Item label="Your instructions" extra="Added to every conversation — who you are, what you work on, how you like answers.">
          <Input.TextArea aria-label="Your instructions" value={instructions} maxLength={2000} showCount autoSize={{ minRows: 3, maxRows: 10 }}
            placeholder="I run the EMEA support team. Answer in British English and show numbers as tables."
            onChange={(event) => setInstructions(event.target.value)}
            onBlur={() => instructions !== settings.instructions && set({ instructions })} />
        </Form.Item>
        <Form.Item label="Rich answers" extra="Charts, calculators, forms and maps inside answers. Off: plain Markdown only.">
          <Switch aria-label="Rich answers" checked={settings.rich_ui} onChange={(rich_ui) => set({ rich_ui })} />
        </Form.Item>
        <Form.Item label="Summarise long conversations" extra="Past three quarters of the budget, older messages are summarised into one, keeping the last few.">
          <Switch aria-label="Summarise long conversations" checked={settings.autocompact} onChange={(autocompact) => set({ autocompact })} />
        </Form.Item>
        <Form.Item label="Context budget" extra="How much a turn may send to the model, in estimated tokens. More remembers more and costs more.">
          <Segmented<number> aria-label="Context budget" value={settings.context_budget}
            onChange={(value) => set({ context_budget: value as AssistantSettings["context_budget"] })}
            options={BUDGETS.map((value) => ({ value, label: `${value / 1000}k` }))} />
        </Form.Item>
      </Form>
      <ToolSwitches />
      <SavedPrompts />
      {extra}
      <Typography.Paragraph className="nx-ai-muted">
        These apply to every conversation. A project can add its own instructions on top.
      </Typography.Paragraph>
    </Drawer>
  );
}

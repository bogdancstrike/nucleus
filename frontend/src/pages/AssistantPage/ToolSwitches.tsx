/**
 * The Data-mode tools, each with a switch (§41). A tool switched off is left
 * out of every turn, so the model cannot call it; the list of switched-off
 * names is the `assistant.tools_off` preference, saved through `/api/me`.
 */
import { useQuery } from "@tanstack/react-query";
import { Skeleton, Switch } from "antd";

import { libraryApi } from "@/api/assistantLibrary";
import { queryKeys } from "@/lib/queryKeys";
import { usePreferences } from "@/settings/PreferencesProvider";

export function ToolSwitches() {
  const { preferences, save } = usePreferences();
  const off = preferences.assistant.tools_off;
  const tools = useQuery({ queryKey: queryKeys.assistantTools(), queryFn: ({ signal }) => libraryApi.tools(signal) });

  const flip = (name: string, on: boolean) =>
    save({ assistant: { tools_off: on ? off.filter((n) => n !== name) : [...new Set([...off, name])] } });

  return (
    <section aria-label="Data mode tools" data-testid="assistant-tools">
      <h3 className="nx-ai-settings-section">Data mode tools</h3>
      <p className="nx-ai-muted">What the assistant may use to answer in Data mode. A tool switched off is never called.</p>
      {tools.isLoading && <Skeleton active title={false} paragraph={{ rows: 3 }} />}
      {tools.isError && <p className="nx-ai-muted">The tools could not be loaded.</p>}
      {tools.data?.map((tool) => (
        <div key={tool.name} className="nx-ai-settings-row">
          <div>
            <span>{tool.label}</span>
            {tool.description && <small>{tool.description}</small>}
          </div>
          <Switch aria-label={tool.label} checked={!off.includes(tool.name)} onChange={(on) => flip(tool.name, on)} />
        </div>
      ))}
    </section>
  );
}

/**
 * `/assistant` — the chatbot, with the history of past conversations (§41).
 *
 * Everything the page shows is in its address (`useAssistantAddress`): the
 * conversation open is a *place* in the path (`/assistant/<id>`), pushed so
 * Back walks to the previous one; the project the rail is narrowed to is
 * `?project=`; the side panel open is `?panel=settings|project`. On a phone
 * the rail and the chat are one column each — the list until a conversation
 * is chosen, then the chat with a way back to the list.
 */

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Button, Grid } from "antd";
import { SettingOutlined } from "@ant-design/icons";

import { assistantApi } from "@/api/assistant";
import { useSmartBack } from "@/app/history";
import { usePageCommands } from "@/commands/CommandContext";
import { AssistantChat } from "@/components/assistant/AssistantChat";
import { NameModal } from "@/components/NameModal";
import { PageHeader } from "@/components/PageHeader";
import { useDebouncedValue } from "@/hooks/useDebouncedValue";
import { queryKeys } from "@/lib/queryKeys";

import { ConversationRail } from "./ConversationRail";
import { ProjectDrawer } from "./ProjectDrawer";
import { SettingsDrawer } from "./SettingsDrawer";
import { useAssistantAddress } from "./useAssistantAddress";
import { useConversationActions } from "./useConversationActions";
import { useProjects } from "./useProjects";

export default function AssistantPage() {
  const address = useAssistantAddress();
  const { conversationId, project, projectId, panel, open, showPanel, closePanel } = address;
  const back = useSmartBack();
  const phone = !Grid.useBreakpoint().md;
  const [search, setSearch] = useState("");
  const q = useDebouncedValue(search.trim(), 250);
  const projects = useProjects();
  const { renaming, setRenaming, rename, remove } = useConversationActions(address);

  const list = useQuery({
    queryKey: queryKeys.assistantConversations(q, project),
    queryFn: ({ signal }) => assistantApi.conversations(q, signal, project),
  });
  const usage = useQuery({ queryKey: queryKeys.assistantUsage(), queryFn: ({ signal }) => assistantApi.usage(signal) });
  const items = list.data?.items ?? [];

  usePageCommands("assistant", [
    { id: "assistant.new", label: "Start a new conversation with the assistant", keywords: "ai chat new ask", run: () => open(null) },
  ]);

  const showRail = !phone || !conversationId;
  const showChat = !phone || Boolean(conversationId) || items.length === 0;
  const currentProject = projects.projects.find((p) => p.id === projectId) ?? null;

  return (
    <div className="nx-ai-page" data-testid="assistant-page">
      <PageHeader
        title={<span>Ask <em>Nucleus</em></span>}
        subtitle="A general assistant, or — in Data mode — one that reads your records and cites them."
        onBack={phone && conversationId ? () => back(project ? `/assistant?project=${project}` : "/assistant") : undefined}
        actions={
          <Button icon={<SettingOutlined />} onClick={() => showPanel("settings")} data-testid="assistant-settings-open">
            Settings
          </Button>
        }
      />
      <div className="nx-ai-layout">
        {showRail && (
          <ConversationRail address={address} projects={projects} list={list} usage={usage.data} search={search}
            onSearch={setSearch} filtered={Boolean(q)} onRename={setRenaming} onRemove={remove} />
        )}
        {showChat && (
          <section className="nx-ai-main nx-glass" aria-label="Conversation">
            <AssistantChat
              key={conversationId ?? `new-${projectId ?? ""}`}
              conversationId={conversationId}
              projectId={projectId}
              onConversationChange={(id) => open(id, { replace: true })}
            />
          </section>
        )}
      </div>
      <SettingsDrawer open={panel === "settings"} onClose={closePanel} />
      <ProjectDrawer open={panel === "project"} project={currentProject} data={projects} onClose={closePanel} />
      <NameModal
        open={Boolean(renaming)}
        title="Rename conversation"
        label="Title"
        initial={renaming?.title ?? ""}
        okText="Rename"
        onClose={() => setRenaming(null)}
        onSubmit={(title) => renaming && void rename(renaming, title)}
      />
    </div>
  );
}

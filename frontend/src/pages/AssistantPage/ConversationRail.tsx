/**
 * The rail of past conversations (§41): a new chat, the project switcher, a
 * search, and each conversation with rename, move to a project and delete.
 * The search is a filter on the list, so it is local state; the project is in
 * the address.
 */
import type { UseQueryResult } from "@tanstack/react-query";
import { Button, Dropdown, Input, Skeleton } from "antd";
import type { MenuProps } from "antd";

import type { AiUsage, Conversation, ConversationPage } from "@/api/assistant";
import { AstIcon as AiIcon } from "@/components/icons/AstIcon";
import { relativeTime } from "@/lib/time";

import { ProjectSwitcher } from "./ProjectSwitcher";
import type { AssistantAddress } from "./useAssistantAddress";
import type { ProjectsData } from "./useProjects";

interface RailProps {
  address: AssistantAddress;
  projects: ProjectsData;
  list: UseQueryResult<ConversationPage>;
  usage?: AiUsage;
  search: string;
  onSearch: (value: string) => void;
  filtered: boolean;
  onRename: (convo: Conversation) => void;
  onRemove: (convo: Conversation) => void;
}

function emptyText(filtered: boolean, project: string | null) {
  if (filtered) return "No conversation matches.";
  if (project === "none") return "Every conversation is in a project.";
  if (project) return "Nothing in this project yet. A new conversation started here is filed in it.";
  return "No conversations yet.";
}

export function ConversationRail({ address, projects, list, usage, search, onSearch, filtered, onRename, onRemove }: RailProps) {
  const { conversationId, project, open } = address;
  const items = list.data?.items ?? [];

  const menu = (convo: Conversation): MenuProps => ({
    items: [
      { key: "rename", label: "Rename", icon: <AiIcon name="pen" size={14} /> },
      {
        key: "move",
        label: "Move to project",
        icon: <AiIcon name="folder" size={14} />,
        children: [
          ...projects.projects.map((p) => ({ key: `move:${p.id}`, label: p.name, disabled: p.id === convo.project_id })),
          ...(projects.projects.length ? [{ type: "divider" as const }] : []),
          { key: "move:", label: "No project", disabled: !convo.project_id },
        ],
      },
      { key: "delete", label: "Delete", danger: true, icon: <AiIcon name="trash" size={14} /> },
    ],
    onClick: ({ key }) => {
      if (key === "rename") onRename(convo);
      else if (key === "delete") onRemove(convo);
      else if (key.startsWith("move:")) projects.file.mutate({ id: convo.id, projectId: key.slice(5) || null });
    },
  });

  return (
    <aside className="nx-ai-rail nx-glass" data-testid="assistant-rail" aria-label="Conversations">
      <div className="nx-ai-rail-head">
        <Button type="primary" block icon={<AiIcon name="plus" />} onClick={() => open(null)} data-testid="assistant-new">
          New conversation
        </Button>
        <ProjectSwitcher address={address} data={projects} />
        <Input.Search allowClear placeholder="Search conversations" value={search} onChange={(event) => onSearch(event.target.value)}
          aria-label="Search conversations" data-testid="assistant-search" />
      </div>
      <div className="nx-ai-rail-list">
        {list.isLoading && <Skeleton active paragraph={{ rows: 6 }} title={false} />}
        {!list.isLoading && items.length === 0 && <p className="nx-ai-muted nx-ai-rail-empty">{emptyText(filtered, project)}</p>}
        {items.map((convo) => (
          <div key={convo.id} className={`nx-ai-rail-item${convo.id === conversationId ? " is-active" : ""}`} data-testid="assistant-conversation">
            <button type="button" className="nx-ai-rail-open" onClick={() => open(convo.id)}>
              <span className="nx-ai-rail-title">{convo.title}</span>
              <span className="nx-ai-rail-meta">
                <span className={`nx-ai-modetag nx-ai-modetag--${convo.mode}`}>{convo.mode === "data" ? "Data" : "General"}</span>
                {relativeTime(convo.last_message_at ?? convo.created_at)}
              </span>
            </button>
            <Dropdown trigger={["click"]} menu={menu(convo)}>
              <button type="button" className="nx-ai-iconbtn" aria-label={`Actions for ${convo.title}`}>⋯</button>
            </Dropdown>
          </div>
        ))}
      </div>
      {usage && (
        <div className="nx-ai-rail-foot" data-testid="assistant-usage">
          {usage.tokens.toLocaleString()} tokens in 30 days · {usage.real ? usage.model : "offline model"}
        </div>
      )}
    </aside>
  );
}

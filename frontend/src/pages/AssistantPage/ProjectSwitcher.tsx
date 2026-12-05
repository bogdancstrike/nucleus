/**
 * The rail's project switcher (§41): narrow the conversations to a project, to
 * those in none, or show them all — kept in the address — and make, rename,
 * re-instruct or delete a project. A new chat started while a project is
 * chosen is filed in it.
 */
import { App, Dropdown, Select } from "antd";
import type { MenuProps } from "antd";
import { useState } from "react";

import type { AssistantProject } from "@/api/assistantLibrary";
import { AstIcon as AiIcon } from "@/components/icons/AstIcon";
import { NameModal } from "@/components/NameModal";

import type { AssistantAddress } from "./useAssistantAddress";
import type { ProjectsData } from "./useProjects";

const ALL = "__all";

/** All, none, then each project with how many conversations it holds. */
function projectOptions(projects: AssistantProject[]) {
  return [
    { value: ALL, label: "All conversations" },
    { value: "none", label: "Not in a project" },
    ...projects.map((p) => ({
      value: p.id,
      label: (
        <span className="nx-ai-project-option">
          <span>{p.name}</span>
          <span className="nx-ai-project-count">{p.conversation_count}</span>
        </span>
      ),
    })),
  ];
}

/** New project always; the rest only with a project chosen. */
function actionItems(current: AssistantProject | null): MenuProps["items"] {
  return [
    { key: "new", label: "New project", icon: <AiIcon name="plus" size={14} /> },
    ...(current
      ? [
          { key: "instructions", label: "Instructions…", icon: <AiIcon name="pen" size={14} /> },
          { key: "rename", label: "Rename", icon: <AiIcon name="pen" size={14} /> },
          { type: "divider" as const },
          { key: "delete", label: "Delete project", danger: true, icon: <AiIcon name="trash" size={14} /> },
        ]
      : []),
  ];
}

export function ProjectSwitcher({ address, data }: { address: AssistantAddress; data: ProjectsData }) {
  const { modal } = App.useApp();
  const { project, projectId, setProject, showPanel } = address;
  const { projects, create, update, remove } = data;
  const [naming, setNaming] = useState<"new" | "rename" | null>(null);
  const current = projects.find((p) => p.id === projectId) ?? null;

  const confirmRemove = () => {
    if (!current) return;
    modal.confirm({
      title: `Delete the project “${current.name}”?`,
      content: "Its conversations are kept, in no project. Its instructions are removed.",
      okText: "Delete",
      okButtonProps: { danger: true },
      onOk: async () => {
        await remove.mutateAsync(current.id);
        setProject(null, { replace: true });
      },
    });
  };

  const submitName = async (name: string) => {
    if (naming === "rename" && current) await update.mutateAsync({ id: current.id, name });
    else {
      const made = await create.mutateAsync(name);
      setProject(made.id);
    }
    setNaming(null);
  };

  return (
    <div className="nx-ai-projects-wrap" data-testid="assistant-projects">
      <div className="nx-ai-projects">
        <Select
          aria-label="Project"
          value={project ?? ALL}
          options={projectOptions(projects)}
          optionLabelProp="label"
          onChange={(value: string) => setProject(value === ALL ? null : value)}
          data-testid="assistant-project-select"
          popupMatchSelectWidth={false}
          suffixIcon={<AiIcon name="folder" size={14} />}
        />
        <Dropdown
          trigger={["click"]}
          menu={{
            items: actionItems(current),
            onClick: ({ key }) => {
              if (key === "new" || key === "rename") setNaming(key);
              else if (key === "instructions") showPanel("project");
              else if (key === "delete") confirmRemove();
            },
          }}
        >
          <button type="button" className="nx-ai-iconbtn" aria-label="Project actions" data-testid="assistant-project-actions">⋯</button>
        </Dropdown>
      </div>
      {current && (
        <button type="button" className="nx-ai-project-note" onClick={() => showPanel("project")} data-testid="assistant-project-note">
          {current.instructions ? current.instructions : "No project instructions yet. Add some…"}
        </button>
      )}
      <NameModal
        open={naming !== null}
        title={naming === "rename" ? "Rename project" : "New project"}
        label="Project name"
        initial={naming === "rename" ? current?.name ?? "" : ""}
        okText={naming === "rename" ? "Rename" : "Make project"}
        saving={create.isPending || update.isPending}
        onClose={() => setNaming(null)}
        onSubmit={(name) => void submitName(name)}
      />
    </div>
  );
}

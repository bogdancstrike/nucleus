/**
 * The reader's saved prompts, to change or delete (§41). They are chosen from
 * the composer's prompt library; here is where they are looked after.
 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { App, Skeleton } from "antd";
import { useState } from "react";

import { libraryApi, type SavedPrompt } from "@/api/assistantLibrary";
import { PromptModal } from "@/components/assistant/chat/PromptModal";
import { AstIcon as AiIcon } from "@/components/icons/AstIcon";
import { queryKeys } from "@/lib/queryKeys";
import { relativeTime } from "@/lib/time";

export function SavedPrompts() {
  const { modal, message } = App.useApp();
  const queryClient = useQueryClient();
  const [editing, setEditing] = useState<SavedPrompt | null>(null);
  const prompts = useQuery({ queryKey: queryKeys.assistantPrompts(), queryFn: ({ signal }) => libraryApi.prompts(signal) });
  const remove = useMutation({
    mutationFn: (id: string) => libraryApi.removePrompt(id),
    onSuccess: async () => {
      message.success("Prompt deleted");
      await queryClient.invalidateQueries({ queryKey: queryKeys.assistantPrompts() });
    },
  });

  const confirmRemove = (prompt: SavedPrompt) =>
    modal.confirm({
      title: `Delete “${prompt.title}”?`,
      okText: "Delete",
      okButtonProps: { danger: true },
      onOk: () => remove.mutateAsync(prompt.id),
    });

  const items = prompts.data?.items ?? [];
  return (
    <section aria-label="Saved prompts" data-testid="assistant-saved-prompts">
      <h3 className="nx-ai-settings-section">Saved prompts</h3>
      {prompts.isLoading && <Skeleton active title={false} paragraph={{ rows: 2 }} />}
      {!prompts.isLoading && items.length === 0 && (
        <p className="nx-ai-muted">None yet. Type a message, open Saved prompts beside the box and save it.</p>
      )}
      {items.map((prompt) => (
        <div key={prompt.id} className="nx-ai-settings-row" data-testid="saved-prompt">
          <div>
            <span>{prompt.title}</span>
            <small>{prompt.used_at ? `Used ${relativeTime(prompt.used_at)}` : "Not used yet"}</small>
          </div>
          <span className="nx-ai-settings-actions">
            <button type="button" className="nx-ai-iconbtn" aria-label={`Edit ${prompt.title}`} onClick={() => setEditing(prompt)}>
              <AiIcon name="pen" size={14} />
            </button>
            <button type="button" className="nx-ai-iconbtn" aria-label={`Delete ${prompt.title}`} onClick={() => confirmRemove(prompt)}>
              <AiIcon name="trash" size={14} />
            </button>
          </span>
        </div>
      ))}
      <PromptModal open={Boolean(editing)} prompt={editing} onClose={() => setEditing(null)} />
    </section>
  );
}

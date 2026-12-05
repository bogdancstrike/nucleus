/**
 * The saved prompts, from the composer (§41): a button that opens them with a
 * search, most recently used first. Choosing one puts its text in the composer
 * (it is not sent, so it can be finished first) and stamps it as used; "Save
 * as prompt" keeps what has been typed for next time.
 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Button, Input, Popover, Skeleton } from "antd";
import { useMemo, useState } from "react";

import { libraryApi, type SavedPrompt } from "@/api/assistantLibrary";
import { AstIcon as AiIcon } from "@/components/icons/AstIcon";
import { queryKeys } from "@/lib/queryKeys";

import { PromptModal } from "./PromptModal";

export function PromptLibrary({ draft, onInsert, disabled }: { draft: string; onInsert: (text: string) => void; disabled?: boolean }) {
  const queryClient = useQueryClient();
  const [open, setOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [search, setSearch] = useState("");
  const prompts = useQuery({
    queryKey: queryKeys.assistantPrompts(),
    queryFn: ({ signal }) => libraryApi.prompts(signal),
    enabled: open,
  });
  const use = useMutation({
    mutationFn: (id: string) => libraryApi.usePrompt(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.assistantPrompts() }),
  });

  const shown = useMemo(() => {
    const q = search.trim().toLowerCase();
    const items = prompts.data?.items ?? [];
    return q ? items.filter((p) => `${p.title}\n${p.text}`.toLowerCase().includes(q)) : items;
  }, [prompts.data, search]);

  const choose = (prompt: SavedPrompt) => {
    onInsert(prompt.text);
    use.mutate(prompt.id);
    setOpen(false);
    setSearch("");
  };

  const content = (
    <div className="nx-ai-prompts" data-testid="prompt-library">
      <Input.Search allowClear placeholder="Search saved prompts" aria-label="Search saved prompts"
        value={search} onChange={(event) => setSearch(event.target.value)} />
      <div className="nx-ai-prompts-list">
        {prompts.isLoading && <Skeleton active title={false} paragraph={{ rows: 3 }} />}
        {!prompts.isLoading && shown.length === 0 && (
          <p className="nx-ai-muted">{search ? "No saved prompt matches." : "No saved prompts yet. Type one in the box and save it here."}</p>
        )}
        {shown.map((prompt) => (
          <button key={prompt.id} type="button" className="nx-ai-prompt" onClick={() => choose(prompt)} data-testid="prompt-choice">
            <span className="nx-ai-prompt-title">{prompt.title}</span>
            <span className="nx-ai-prompt-text">{prompt.text}</span>
          </button>
        ))}
      </div>
      <Button block icon={<AiIcon name="plus" size={14} />} disabled={!draft.trim()} data-testid="prompt-save-draft"
        onClick={() => { setOpen(false); setSaving(true); }}>
        {draft.trim() ? "Save what you typed as a prompt" : "Type a message to save it as a prompt"}
      </Button>
    </div>
  );

  return (
    <>
      <Popover content={content} title="Saved prompts" trigger="click" placement="topLeft" open={open} onOpenChange={setOpen}>
        <Button shape="circle" aria-label="Saved prompts" disabled={disabled} data-testid="prompt-library-open" icon={<AiIcon name="bookmark" />} />
      </Popover>
      <PromptModal open={saving} text={draft} onClose={() => setSaving(false)} />
    </>
  );
}

/**
 * Renaming and deleting a conversation from the rail (§41). Deleting the one
 * open goes back to a new chat, in the same project; both refresh the list,
 * and deleting refreshes the projects' counts.
 */
import { useQueryClient } from "@tanstack/react-query";
import { App } from "antd";
import { useState } from "react";

import { assistantApi, type Conversation } from "@/api/assistant";
import { queryKeys } from "@/lib/queryKeys";

import type { AssistantAddress } from "./useAssistantAddress";

export function useConversationActions({ conversationId, open }: Pick<AssistantAddress, "conversationId" | "open">) {
  const queryClient = useQueryClient();
  const { modal, message } = App.useApp();
  const [renaming, setRenaming] = useState<Conversation | null>(null);

  const rename = async (convo: Conversation, title: string) => {
    await assistantApi.update(convo.id, { title });
    setRenaming(null);
    await queryClient.invalidateQueries({ queryKey: queryKeys.assistantConversations() });
    await queryClient.invalidateQueries({ queryKey: queryKeys.assistantConversation(convo.id) });
  };

  const remove = (convo: Conversation) =>
    modal.confirm({
      title: `Delete “${convo.title}”?`,
      content: "The conversation and every answer in it are removed for good.",
      okText: "Delete",
      okButtonProps: { danger: true },
      onOk: async () => {
        await assistantApi.remove(convo.id);
        message.success("Conversation deleted");
        if (convo.id === conversationId) open(null, { replace: true });
        await queryClient.invalidateQueries({ queryKey: queryKeys.assistantConversations() });
        await queryClient.invalidateQueries({ queryKey: queryKeys.assistantProjects() });
      },
    });

  return { renaming, setRenaming, rename, remove };
}

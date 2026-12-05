/**
 * The reader's assistant projects as data (§41): the list, and creating,
 * renaming, re-instructing and deleting one, and filing a conversation in one.
 * Every change refreshes the projects (their counts) and the conversations.
 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { App } from "antd";

import { assistantApi } from "@/api/assistant";
import { libraryApi, type AssistantProject } from "@/api/assistantLibrary";
import { ApiError } from "@/api/client";
import { queryKeys } from "@/lib/queryKeys";

const failed = (error: unknown, fallback: string) => (error instanceof ApiError ? error.message : fallback);

export function useProjects() {
  const { message } = App.useApp();
  const queryClient = useQueryClient();
  const list = useQuery({ queryKey: queryKeys.assistantProjects(), queryFn: ({ signal }) => libraryApi.projects(signal) });

  const refresh = async () => {
    await queryClient.invalidateQueries({ queryKey: queryKeys.assistantProjects() });
    await queryClient.invalidateQueries({ queryKey: queryKeys.assistantConversations() });
  };

  const create = useMutation({
    mutationFn: (name: string) => libraryApi.createProject({ name }),
    onSuccess: refresh,
    onError: (error) => void message.error(failed(error, "That project could not be made.")),
  });
  const update = useMutation({
    mutationFn: ({ id, ...body }: { id: string; name?: string; instructions?: string }) => libraryApi.updateProject(id, body),
    onSuccess: refresh,
    onError: (error) => void message.error(failed(error, "That project could not be saved.")),
  });
  const remove = useMutation({
    mutationFn: (id: string) => libraryApi.removeProject(id),
    onSuccess: async ({ unassigned }) => {
      message.success(unassigned ? `Project deleted; ${unassigned} conversation${unassigned === 1 ? "" : "s"} moved out of it` : "Project deleted");
      await refresh();
    },
  });
  const file = useMutation({
    mutationFn: ({ id, projectId }: { id: string; projectId: string | null }) => assistantApi.update(id, { project_id: projectId }),
    onSuccess: async (saved, { projectId }) => {
      const name = projects.find((p) => p.id === projectId)?.name;
      message.success(name ? `Moved to ${name}` : "Taken out of its project");
      queryClient.setQueryData(queryKeys.assistantConversation(saved.id), (current: object | undefined) =>
        current ? { ...current, project_id: projectId } : current);
      await refresh();
    },
    onError: (error) => void message.error(failed(error, "That conversation could not be moved.")),
  });

  const projects: AssistantProject[] = list.data?.items ?? [];
  return { list, projects, create, update, remove, file };
}

export type ProjectsData = ReturnType<typeof useProjects>;

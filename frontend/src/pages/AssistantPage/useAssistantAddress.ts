/**
 * What `/assistant` shows, read from and written to its address (§41), so
 * Back walks through it:
 *
 * * the conversation open — the path, `/assistant/<id>`, pushed;
 * * the project the rail is narrowed to — `?project=<id>`, or `none` for the
 *   conversations in no project — kept as the reader moves between
 *   conversations;
 * * the side panel open — `?panel=settings|project` — pushed when opened here,
 *   so Back closes it; landed on with it open, closing just drops it.
 */
import { useLocation, useNavigate, useParams, useSearchParams } from "react-router-dom";

export type RailProject = string | null;

export function useAssistantAddress() {
  const { conversationId = null } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const [params, setParams] = useSearchParams();
  const project: RailProject = params.get("project") || null;
  const panel = params.get("panel");
  /** The project a new conversation is filed in: a real one, not "none". */
  const projectId = project && project !== "none" ? project : null;

  const searchWith = (patch: Record<string, string | null>) => {
    const next = new URLSearchParams(params);
    for (const [key, value] of Object.entries(patch)) {
      if (value === null) next.delete(key);
      else next.set(key, value);
    }
    const text = next.toString();
    return text ? `?${text}` : "";
  };

  const open = (id: string | null, options: { replace?: boolean } = {}) =>
    navigate({ pathname: id ? `/assistant/${id}` : "/assistant", search: searchWith({ panel: null }) }, options);

  /** Narrow the rail; a chat open in another project stays open. */
  const setProject = (next: RailProject, options: { replace?: boolean } = {}) =>
    navigate({ pathname: location.pathname, search: searchWith({ project: next, panel: null }) }, options);

  const showPanel = (name: string) =>
    setParams(new URLSearchParams(searchWith({ panel: name })), { state: { panel: true } });
  const closePanel = () => {
    if ((location.state as { panel?: boolean } | null)?.panel) navigate(-1);
    else setParams(new URLSearchParams(searchWith({ panel: null })), { replace: true });
  };

  return { conversationId, project, projectId, panel, open, setProject, showPanel, closePanel };
}

export type AssistantAddress = ReturnType<typeof useAssistantAddress>;

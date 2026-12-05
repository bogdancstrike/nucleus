import { useEffect, useMemo } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { BgColorsOutlined, ColumnHeightOutlined, MoonOutlined, SunOutlined } from "@ant-design/icons";

import { searchApi } from "@/api/search";
import { FEATURES, useFeatures } from "@/settings/features";
import { type PageCommand } from "@/commands/CommandContext";
import { useDebouncedValue } from "@/hooks/useDebouncedValue";
import { useAppearance } from "@/theme/AppearanceProvider";
import type { Density } from "@/theme/tokens";
import { queryKeys } from "@/lib/queryKeys";

import { MIN_RECORD_TERM } from "./palette";

/**
 * Matching records, from the server, while the palette is open.
 *
 * Debounced and gated on two characters: one letter matches most of the
 * database and the request would be thrown away by the next keystroke
 * anyway. Disabled while the palette is closed, so a page with the provider
 * mounted costs nothing.
 *
 * Only an answer to *what is typed now* is returned. The previous term's
 * records used to stay on screen (as placeholder data) under the new term —
 * "tic" answers shown for "ticket" — and a slow early answer could land after
 * a later one. Each term has its own cache entry, the requests for terms
 * already typed past are cancelled, and while the current one is out the
 * palette says it is searching instead of showing somebody else's results.
 */
export function useRecordHits(open: boolean, query: string) {
  const features = useFeatures();
  const queryClient = useQueryClient();
  const typed = query.trim();
  const term = useDebouncedValue(typed, 200);
  const enabled = open && term.length >= MIN_RECORD_TERM && features(FEATURES.globalSearch);
  const hits = useQuery({
    queryKey: queryKeys.paletteSearch(term),
    queryFn: ({ signal }) => searchApi.global(term, signal),
    enabled,
    staleTime: 15_000,
  });

  // Whatever is still in flight for an earlier term is abandoned.
  useEffect(() => {
    const current = queryKeys.paletteSearch(term);
    void queryClient.cancelQueries({
      queryKey: queryKeys.paletteSearch(),
      predicate: (candidate) => JSON.stringify(candidate.queryKey) !== JSON.stringify(current),
    });
  }, [queryClient, term]);

  const fresh = enabled && term === typed && hits.isSuccess;
  const records = useMemo(
    () =>
      fresh
        ? (hits.data?.groups ?? []).flatMap((group) =>
            group.items.map((hit) => ({ hit, path: group.path, dataset: group.label })),
          )
        : [],
    [fresh, hits.data],
  );
  // Searching: the server will be asked (or is being asked) about what is typed.
  const searching =
    open && typed.length >= MIN_RECORD_TERM && features(FEATURES.globalSearch) && !fresh && !hits.isError;
  return { records, hits, term, searching };
}

/** Theme and density, from anywhere: the appearance commands the palette always offers. */
export function useSettingsCommands(): PageCommand[] {
  const { appearance, mode, density, setAppearance, setDensity } = useAppearance();
  return useMemo(
    () => [
      {
        id: "theme",
        label: mode === "dark" ? "Switch to the light theme" : "Switch to the dark theme",
        icon: mode === "dark" ? <SunOutlined /> : <MoonOutlined />,
        keywords: "appearance dark light colour color theme",
        run: () => setAppearance(mode === "dark" ? "light" : "dark"),
      },
      {
        id: "theme-system",
        label: "Follow the system theme",
        icon: <BgColorsOutlined />,
        keywords: "appearance auto os system",
        run: () => setAppearance("system"),
      },
      ...(["compact", "middle", "comfortable"] as Density[])
        .filter((option) => option !== density)
        .map((option) => ({
          id: `density-${option}`,
          label: `Use ${option} density`,
          icon: <ColumnHeightOutlined />,
          keywords: "density rows spacing size table",
          run: () => setDensity(option),
        })),
    ],
    [mode, density, setAppearance, setDensity, appearance],
  );
}

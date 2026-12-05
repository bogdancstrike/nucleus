import type { ReactNode } from "react";
import { FileSearchOutlined, SearchOutlined, ThunderboltOutlined } from "@ant-design/icons";
import { useMemo } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { FEATURES, navItemFlag, useFeatures } from "@/settings/features";
import { NAV_GROUPS, NAV_ITEMS, selectedKeyFor } from "@/app/navigation";
import { useAuth } from "@/auth/AuthProvider";
import { useCommands } from "@/commands/CommandContext";

import { recordAddress, type PaletteEntry } from "./palette";
import { useSettingsCommands, type useRecordHits } from "./paletteHooks";

/** What a row draws and does. */
export interface Row {
  icon: ReactNode;
  label: string;
  hint?: string;
  shortcut?: string;
  run: () => void;
}

/**
 * Every row the palette could show, before the query narrows it: this page's
 * own commands, every destination the reader may open, the records the server
 * found, saved views and the appearance settings. Plus the current page's
 * name, for the first group's heading.
 */
export function usePaletteEntries(records: ReturnType<typeof useRecordHits>["records"]) {
  const { commands } = useCommands();
  const navigate = useNavigate();
  const location = useLocation();
  const { can } = useAuth();
  const features = useFeatures();
  const currentLabel = useMemo(() => {
    const key = selectedKeyFor(location.pathname);
    return NAV_ITEMS.find((item) => item.key === key)?.label ?? "this page";
  }, [location.pathname]);

  const settingsCommands = useSettingsCommands();

  const entries: PaletteEntry<Row>[] = [
    ...commands.map((command) => ({
      group: "page" as const,
      value: `page:${command.id}:${command.label} ${command.keywords ?? ""}`,
      extra: { icon: command.icon ?? <ThunderboltOutlined />, label: command.label, shortcut: command.shortcut, run: command.run },
    })),
    ...NAV_GROUPS.flatMap((group) =>
      group.items
        .filter((item) => can(item.permission))
        // Switched-off features are not offered (§27).
        .filter((item) => {
          const flag = navItemFlag(item);
          return !flag || features(flag);
        })
        .map((item) => ({
          group: "general" as const,
          // Keyed on the destination alone, so a page listed under two
          // sections is offered once.
          value: `nav:${item.key}:${group.label} ${item.label}`,
          key: item.key,
          extra: { icon: item.icon, label: item.label, hint: group.label, run: () => navigate(item.key) },
        })),
    ).filter((entry, index, all) => all.findIndex((other) => other.key === entry.key) === index),
    ...records.map(({ hit, path, dataset }) => ({
      group: "records" as const,
      // The matched text is *in* the value: these are scored like every other
      // row, and a record found by its description must not score zero.
      value: `record:${hit.resource_type}:${hit.id}:${hit.label} ${hit.summary} ${hit.snippet}`,
      extra: {
        icon: <FileSearchOutlined />,
        label: hit.label,
        hint: `${dataset} · ${hit.matched_label}`,
        run: () => navigate(recordAddress(hit, path)),
      },
    })),
    ...[
      features(FEATURES.savedViews) && { value: "view:saved-searches", label: "All saved searches", to: "/explore?panel=saved" },
      features(FEATURES.favorites) && { value: "view:favorites", label: "Favorites", to: "/favorites" },
    ]
      .filter((view): view is { value: string; label: string; to: string } => Boolean(view))
      .map((view) => ({
        group: "views" as const,
        value: view.value + " " + view.label,
        extra: { icon: <SearchOutlined />, label: view.label, run: () => navigate(view.to) },
      })),
    ...settingsCommands.map((command) => ({
      group: "settings" as const,
      value: `setting:${command.id}:${command.label} ${command.keywords ?? ""}`,
      extra: { icon: command.icon, label: command.label, run: command.run },
    })),
  ];

  return { entries, currentLabel };
}

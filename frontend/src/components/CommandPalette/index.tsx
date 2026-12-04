import { Fragment, useEffect, useMemo, useState, type ReactNode } from "react";
import { Command, defaultFilter } from "cmdk";
import { FileSearchOutlined, SearchOutlined, ThunderboltOutlined } from "@ant-design/icons";
import { useLocation, useNavigate } from "react-router-dom";

import { FEATURES, navItemFlag, useFeatures } from "@/settings/features";
import { NAV_GROUPS, NAV_ITEMS, selectedKeyFor } from "@/app/navigation";
import { useAuth } from "@/auth/AuthProvider";
import { useCommands } from "@/commands/CommandContext";

import { orderGroups, recordAddress, type PaletteGroup } from "./palette";

import { useRecordHits, useSettingsCommands } from "./paletteHooks";

export { CommandTrigger } from "./CommandTrigger";
export { isMacPlatform, recordAddress } from "./palette";

/**
 * The command palette (§31) — fast search and fast actions, on `cmdk`.
 *
 * Not a search *page*. It is the keyboard route to anywhere and anything: type
 * three letters, hit Enter, be there. Four groups, in the order somebody
 * reaches for them:
 *
 * 1. **On this page** — what the current screen can do right now. Pages
 *    contribute these through `usePageCommands`, so the group is never stale.
 * 2. **Records** — the records themselves, from the server, once two letters
 *    are typed. This is what the palette is *for*: somebody who knows
 *    "TSK-00042" should reach it without choosing a page first, and the
 *    alternative is three navigations and a filter. It was "later" for the
 *    life of the project (§31, §32).
 * 3. **General** — every destination in the application.
 * 4. **Quick views** — saved searches and saved views, the things somebody
 *    returns to daily.
 * 5. **Settings** — appearance and density, the two preferences people change
 *    often enough to want without hunting for a screen.
 *
 * `cmdk` does the fuzzy matching and the keyboard model; everything here is
 * about what goes in the list.
 */
export function CommandPalette() {
  const { open, setOpen, commands } = useCommands();
  const navigate = useNavigate();
  const location = useLocation();
  const { can } = useAuth();
  const features = useFeatures();
  const [query, setQuery] = useState("");

  // A palette that reopens showing the last search is a palette that answers
  // the previous question.
  useEffect(() => {
    if (open) setQuery("");
  }, [open]);

  const close = (run: () => void) => {
    setOpen(false);
    run();
  };

  const { records, hits, term } = useRecordHits(open, query);

  const currentLabel = useMemo(() => {
    const key = selectedKeyFor(location.pathname);
    return NAV_ITEMS.find((item) => item.key === key)?.label ?? "this page";
  }, [location.pathname]);

  const settingsCommands = useSettingsCommands();

  const navItems = NAV_GROUPS.flatMap((group) =>
    group.items
      .filter((item) => can(item.permission))
      .filter((item) => {
        // Switched-off features are not offered (§27).
        const flag = navItemFlag(item);
        return !flag || features(flag);
      })
      .map((item) => ({ item, group: group.label, value: `nav:${item.key}:${group.label} ${item.label}` })),
  );
  const pageItems = commands.map((command) => ({
    command,
    value: `page:${command.id}:${command.label} ${command.keywords ?? ""}`,
  }));
  const recordItems = records.map((record) => ({
    ...record,
    // The matched text is *in* the value, because cmdk filters every item
    // against the term again — including these, which the server already
    // matched. Without the snippet, a record found by its description is
    // mounted and then hidden by a fuzzy match against its reference.
    value: `record:${record.hit.resource_type}:${record.hit.id}:${record.hit.label} ${record.hit.summary} ${record.hit.snippet}`,
  }));
  const viewItems = [
    features(FEATURES.savedViews) && { value: "view:saved-searches", label: "All saved searches", to: "/explore?panel=saved" },
    features(FEATURES.favorites) && { value: "view:favorites", label: "Favorites", to: "/favorites" },
  ].filter((view): view is { value: string; label: string; to: string } => Boolean(view));
  const settingItems = settingsCommands.map((command) => ({
    command,
    value: `setting:${command.id}:${command.label} ${command.keywords ?? ""}`,
  }));

  const groups: PaletteGroup<ReactNode>[] = [
    {
      key: "page",
      values: pageItems.map((entry) => entry.value),
      node: pageItems.length > 0 && (
        <Command.Group heading={`On ${currentLabel}`}>
          {pageItems.map(({ command, value }) => (
            <Command.Item key={command.id} value={value} onSelect={() => close(command.run)}>
              <span className="nu-cmdk-icon">{command.icon ?? <ThunderboltOutlined />}</span>
              <span className="nu-cmdk-label">{command.label}</span>
              {command.shortcut && <kbd>{command.shortcut}</kbd>}
            </Command.Item>
          ))}
        </Command.Group>
      ),
    },
    {
      // Pages before records: typing a page's name and pressing Enter should
      // open the page, not the first ticket that mentions the word (equal
      // scores keep this order; audit A).
      key: "general",
      values: navItems.map((entry) => entry.value),
      node: (
        <Command.Group heading="General">
          {navItems.map(({ item, group, value }) => (
            <Command.Item key={item.key} value={value} onSelect={() => close(() => navigate(item.key))}>
              <span className="nu-cmdk-icon">{item.icon}</span>
              <span className="nu-cmdk-label">{item.label}</span>
              <span className="nu-cmdk-hint">{group}</span>
            </Command.Item>
          ))}
        </Command.Group>
      ),
    },
    {
      key: "records",
      values: recordItems.map((entry) => entry.value),
      node: recordItems.length > 0 && (
        <Command.Group heading={`Records matching “${hits.data?.query ?? term}”`}>
          {recordItems.map(({ hit, path, dataset, value }) => (
            <Command.Item
              key={`${hit.resource_type}:${hit.id}`}
              value={value}
              onSelect={() => close(() => navigate(recordAddress(hit, path)))}
            >
              <span className="nu-cmdk-icon">
                <FileSearchOutlined />
              </span>
              <span className="nu-cmdk-label">{hit.label}</span>
              <span className="nu-cmdk-hint">
                {dataset} · {hit.matched_label}
              </span>
            </Command.Item>
          ))}
        </Command.Group>
      ),
    },
    {
      key: "views",
      values: viewItems.map((entry) => entry.value),
      node: (
        <Command.Group heading="Quick views">
          {viewItems.map((view) => (
            <Command.Item key={view.value} value={view.value} onSelect={() => close(() => navigate(view.to))}>
              <span className="nu-cmdk-icon">
                <SearchOutlined />
              </span>
              <span className="nu-cmdk-label">{view.label}</span>
            </Command.Item>
          ))}
        </Command.Group>
      ),
    },
    {
      key: "settings",
      values: settingItems.map((entry) => entry.value),
      node: (
        <Command.Group heading="Settings">
          {settingItems.map(({ command, value }) => (
            <Command.Item key={command.id} value={value} onSelect={() => close(command.run)}>
              <span className="nu-cmdk-icon">{command.icon}</span>
              <span className="nu-cmdk-label">{command.label}</span>
            </Command.Item>
          ))}
        </Command.Group>
      ),
    },
  ];

  return (
    <Command.Dialog
      open={open}
      onOpenChange={setOpen}
      label="Command palette"
      className="nu-cmdk"
      shouldFilter
    >
      <div className="nu-cmdk-input">
        <SearchOutlined />
        <Command.Input
          value={query}
          onValueChange={setQuery}
          placeholder="Search pages, records and actions…"
          autoFocus
        />
        <kbd>esc</kbd>
      </div>

      <Command.List>
        <Command.Empty>
          <span className="nu-cmdk-empty">Nothing matches “{query}”.</span>
        </Command.Empty>
        {orderGroups(groups, query, defaultFilter).map((group) => (
          <Fragment key={group.key}>{group.node}</Fragment>
        ))}
      </Command.List>
      <div className="nx-fd-cmdk-foot" aria-hidden="true">
        <span><kbd>↑</kbd><kbd>↓</kbd> Navigate</span>
        <span><kbd>↵</kbd> Open</span>
        <span><kbd>esc</kbd> Close</span>
        <span className="nx-fd-push">Commands for this page come first</span>
      </div>
    </Command.Dialog>
  );
}

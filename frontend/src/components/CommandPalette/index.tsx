import { useEffect, useRef, useState } from "react";
import { Command, defaultFilter } from "cmdk";
import { LoadingOutlined, SearchOutlined, StarOutlined } from "@ant-design/icons";

import { useCommands } from "@/commands/CommandContext";

import { firstValue, rankEntries, type GroupKey, type PaletteEntry } from "./palette";
import { usePaletteEntries, type Row } from "./paletteEntries";

import { useRecordHits } from "./paletteHooks";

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
 * `cmdk` gives the dialog and the keyboard model; the scoring and the order
 * are `rankEntries`, so the groups stay put while somebody types and the top
 * row — what Enter runs — is the best match. The highlight is held here too:
 * it rests on the best match after each keystroke, survives a late answer
 * from the server, and stays where the arrow keys put it.
 */
const HEADINGS: Record<GroupKey, string> = {
  page: "On this page",
  general: "Go to",
  records: "Records",
  views: "Quick views",
  settings: "Settings",
};

export function CommandPalette() {
  const { open, setOpen } = useCommands();
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState("");
  // Whether the reader has moved the highlight themselves since they last typed.
  const moved = useRef(false);
  // When they last pressed an arrow key or moved the pointer over the list:
  // cmdk also changes the value on its own when rows mount, and that is not
  // the reader choosing a row.
  const intent = useRef(0);
  // What had focus before the palette opened, to give it back on close.
  const before = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (open) {
      before.current = document.activeElement instanceof HTMLElement ? document.activeElement : null;
      return;
    }
    const back = before.current;
    before.current = null;
    // After the dialog has unmounted; a row that navigated may have taken the
    // element away with the page, and then there is nothing to go back to.
    if (back) requestAnimationFrame(() => back.isConnected && back.focus());
  }, [open]);

  // A palette that reopens showing the last search is a palette that answers
  // the previous question.
  useEffect(() => {
    if (open) setQuery("");
  }, [open]);

  const close = (run: () => void) => {
    setOpen(false);
    run();
  };

  const { records, hits, term, searching } = useRecordHits(open, query);

  const { entries, currentLabel } = usePaletteEntries(records);

  // cmdk trims the values it reports back; trimmed here too, so the row the
  // reader highlighted is recognised as still on the list.
  const ranked = rankEntries(
    entries.map((entry) => ({ ...entry, value: entry.value.trim() })),
    query,
    defaultFilter,
  );
  const top = firstValue(ranked);
  const shown = new Set([...(ranked.best ? [ranked.best.value] : []), ...ranked.groups.flatMap((group) => group.entries.map((entry) => entry.value))]);

  // A keystroke puts the highlight back on the best match; anything else —
  // records arriving, a group filling in — leaves it where the reader put it,
  // unless the row it was on has gone.
  useEffect(() => {
    moved.current = false;
    setSelected(top);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [query, open]);
  useEffect(() => {
    if (!moved.current || !shown.has(selected)) setSelected(top);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [top, shown.size]);

  const item = (entry: PaletteEntry<Row>) => (
    <Command.Item key={entry.value} value={entry.value} onSelect={() => close(entry.extra.run)}>
      <span className="nu-cmdk-icon">{entry.extra.icon}</span>
      <span className="nu-cmdk-label">{entry.extra.label}</span>
      {entry.extra.hint && <span className="nu-cmdk-hint">{entry.extra.hint}</span>}
      {entry.extra.shortcut && <kbd>{entry.extra.shortcut}</kbd>}
    </Command.Item>
  );

  const nothing = query.trim() !== "" && !ranked.best && !searching;

  return (
    <Command.Dialog
      open={open}
      onOpenChange={setOpen}
      label="Command palette"
      className="nu-cmdk"
      shouldFilter={false}
      loop
      value={selected}
      onValueChange={(next) => {
        if (Date.now() - intent.current > 400) return;
        moved.current = true;
        setSelected(next);
      }}
      onKeyDown={(event) => {
        if (["ArrowUp", "ArrowDown", "Home", "End", "PageUp", "PageDown"].includes(event.key) || (event.ctrlKey && ["j", "k", "n", "p"].includes(event.key))) {
          intent.current = Date.now();
        }
      }}
      onPointerMove={() => {
        intent.current = Date.now();
      }}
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
        {ranked.best && (
          <Command.Group heading="Best match">{item(ranked.best)}</Command.Group>
        )}
        {ranked.groups.map((group) =>
          group.key === "records" ? (
            (group.entries.length > 0 || searching) && (
              <Command.Group key={group.key} heading={`Records matching “${hits.data?.query ?? term}”`}>
                {group.entries.map(item)}
                {searching && (
                  <Command.Loading>
                    <span className="nu-cmdk-loading">
                      <LoadingOutlined /> Searching records…
                    </span>
                  </Command.Loading>
                )}
              </Command.Group>
            )
          ) : (
            group.entries.length > 0 && (
              <Command.Group key={group.key} heading={group.key === "page" ? `On ${currentLabel}` : HEADINGS[group.key]}>
                {group.entries.map(item)}
              </Command.Group>
            )
          ),
        )}
        {nothing && (
          <div className="nu-cmdk-empty" role="status">
            <StarOutlined />
            <span>Nothing matches “{query.trim()}”.</span>
            <small>Try a page name, a record reference such as TSK-00042, or an action.</small>
          </div>
        )}
      </Command.List>
      <div className="nx-fd-cmdk-foot" aria-hidden="true">
        <span><kbd>↑</kbd><kbd>↓</kbd> Move</span>
        <span><kbd>↵</kbd> Open</span>
        <span><kbd>esc</kbd> Close</span>
        <span className="nx-fd-push">{top ? "Enter runs the highlighted row" : "Type to search"}</span>
      </div>
    </Command.Dialog>
  );
}

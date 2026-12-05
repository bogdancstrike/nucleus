import { SearchOutlined } from "@ant-design/icons";
import { Command, defaultFilter } from "cmdk";

import { usePaletteEntries } from "@/components/CommandPalette/paletteEntries";
import { rankEntries } from "@/components/CommandPalette/palette";

import { PreviewStage } from "./PreviewStage";

const HEADINGS: Record<string, string> = { page: "On this page", general: "Go to", records: "Records", views: "Saved views", settings: "Settings" };

/**
 * The command palette as Ctrl K opens it: the real entries this reader would
 * get — pages, actions, settings — drawn with the palette's own parts.
 */
export default function PalettePreview() {
  const { entries } = usePaletteEntries([]);
  const ranked = rankEntries(entries.map((entry) => ({ ...entry, value: entry.value.trim() })), "", defaultFilter);
  return (
    <PreviewStage width={720}>
      <Command className="nu-cmdk nx-ob-cmdk" label="Command palette preview" shouldFilter={false}>
        <div className="nu-cmdk-input">
          <SearchOutlined />
          <Command.Input placeholder="Search pages, records and actions…" readOnly />
          <kbd>esc</kbd>
        </div>
        <Command.List>
          {ranked.groups.filter((group) => group.entries.length).slice(0, 3).map((group) => (
            <Command.Group key={group.key} heading={HEADINGS[group.key] ?? group.key}>
              {group.entries.slice(0, 5).map((entry) => (
                <Command.Item key={entry.value} value={entry.value}>
                  <span className="nu-cmdk-icon">{entry.extra.icon}</span>
                  <span className="nu-cmdk-label">{entry.extra.label}</span>
                  {entry.extra.hint && <span className="nu-cmdk-hint">{entry.extra.hint}</span>}
                  {entry.extra.shortcut && <kbd>{entry.extra.shortcut}</kbd>}
                </Command.Item>
              ))}
            </Command.Group>
          ))}
        </Command.List>
      </Command>
    </PreviewStage>
  );
}

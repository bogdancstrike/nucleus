import { Segmented } from "antd";

import { useUrlParam } from "@/framework";
import { useUrlOverlay } from "@/hooks/useUrlOverlay";

import { STARTERS, STARTER_GROUPS } from "../docs/templateRegistry";
import { StarterCard } from "./StarterCard";
import { StarterModal } from "./StarterModal";

/** The starter templates: a group filter, a card per starter, and the open one full size. */
export function StarterGallery() {
  // In the address (`?template=wizard`), pushed: back closes it, a link opens it.
  const template = useUrlOverlay("template");
  const opened = STARTERS.find((starter) => starter.id === template.value) ?? null;
  // The group filter is in the address too, so Back undoes it.
  const [group, setGroup] = useUrlParam("group", { fallback: "all", allowed: ["all", ...STARTER_GROUPS.map((g) => g.key)] });
  const starters = STARTERS.filter((starter) => group === "all" || starter.group === group);

  return (
    <section className="nx-tpl-section" aria-labelledby="starters-title" data-testid="starters">
      <h2 id="starters-title" className="nx-doc-grouptitle">Start a page from a template</h2>
      <p className="nx-doc-muted">
        {STARTERS.length} starter pages, each a real page built from the shared components. Open one to see it full
        size and copy its TSX.
      </p>
      <Segmented
        aria-label="Template group"
        data-testid="starter-groups"
        value={group}
        onChange={(value) => setGroup(value as typeof group)}
        options={[{ value: "all", label: `All · ${STARTERS.length}` }, ...STARTER_GROUPS.map((g) => ({ value: g.key, label: `${g.label} · ${STARTERS.filter((s) => s.group === g.key).length}` }))]}
      />
      <div className="nx-tpl-grid">
        {starters.map((starter) => (
          <StarterCard key={starter.id} starter={starter} onOpen={() => template.open(starter.id)} />
        ))}
      </div>
      <StarterModal starter={opened} onClose={template.close} />
    </section>
  );
}

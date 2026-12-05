/** How the graph is drawn — kept for next time, on this device. */
import { Button, Segmented, Slider, Switch, Typography } from "antd";

import type { GraphSettings } from "@/components/graph/ForceGraph";

import type { Workbench } from "./useWorkbench";

const { Text } = Typography;

function Row({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="nu-gw-setting">
      <Text>{label}</Text>
      {children}
    </div>
  );
}

function Toggle({ w, name, label }: { w: Workbench; name: "edgeLabels" | "arrows" | "pinOnDrag" | "hoverFocus"; label: string }) {
  return (
    <Row label={label}>
      <Switch checked={w.settings[name]} onChange={(on) => w.setSettings({ [name]: on })} aria-label={label} data-testid={`graph-setting-${name}`} />
    </Row>
  );
}

export function SettingsPanel({ w }: { w: Workbench }) {
  return (
    <div className="nu-gw-settings" data-testid="graph-settings-panel">
      <Row label="Names">
        <Segmented<GraphSettings["labels"]>
          value={w.settings.labels}
          onChange={(labels) => w.setSettings({ labels })}
          aria-label="Names"
          data-testid="graph-setting-labels"
          options={[{ value: "auto", label: "Auto" }, { value: "all", label: "All" }, { value: "none", label: "None" }]}
        />
      </Row>
      <Row label="Size by">
        <Segmented<GraphSettings["sizeBy"]>
          value={w.settings.sizeBy}
          onChange={(sizeBy) => w.setSettings({ sizeBy })}
          aria-label="Size by"
          data-testid="graph-setting-size"
          options={[{ value: "given", label: "Default" }, { value: "degree", label: "Links" }, { value: "uniform", label: "Same" }]}
        />
      </Row>
      <Row label="Spacing">
        <Slider
          className="nu-gw-slider"
          min={0.5}
          max={2}
          step={0.1}
          value={w.settings.spacing}
          onChange={(spacing: number) => w.setSettings({ spacing })}
          aria-label="Spacing"
          tooltip={{ formatter: (value) => `${value ?? 1}×` }}
        />
      </Row>
      <Toggle w={w} name="edgeLabels" label="Link names" />
      <Toggle w={w} name="arrows" label="Arrows" />
      <Toggle w={w} name="pinOnDrag" label="Pin where dropped" />
      <Toggle w={w} name="hoverFocus" label="Light up neighbours on hover" />
      <Button block onClick={() => w.setSettings(null)} data-testid="graph-settings-defaults">
        Restore defaults
      </Button>
    </div>
  );
}

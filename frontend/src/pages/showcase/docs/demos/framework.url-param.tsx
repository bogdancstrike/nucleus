import { Segmented, Tag } from "antd";

import { useUrlParam } from "@/framework";

export default function FrameworkUrlParam() {
  // Look at the address bar: ?demo-tab=history. Reload, or press Back — the tab is kept.
  const [tab, setTab] = useUrlParam("demo-tab", { fallback: "overview", allowed: ["overview", "history", "files"], place: true });
  return (
    <div className="nx-doc-col">
      <Segmented options={["overview", "history", "files"]} value={tab} onChange={(value) => setTab(value as typeof tab)} />
      <Tag bordered={false}>tab = {tab}</Tag>
    </div>
  );
}

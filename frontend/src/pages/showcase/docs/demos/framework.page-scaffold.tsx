import { Button, Select } from "antd";

import { PageScaffold, StatusTag } from "@/framework";

export default function FrameworkPageScaffold() {
  return (
    <div style={{ height: 260, display: "flex", flexDirection: "column" }}>
      <PageScaffold
        title={<>Background <em>jobs</em></>}
        subtitle="57 jobs · refreshed a minute ago"
        actions={<Button type="primary">New job</Button>}
        search={{ placeholder: "Search jobs", "aria-label": "Search jobs" }}
        toolbar={<Select placeholder="Status" style={{ width: 140 }} options={[{ value: "DONE", label: "Done" }]} />}
      >
        <div style={{ padding: 12 }}>
          The body sits in the glass panel — a table, usually. <StatusTag status="DONE" />
        </div>
      </PageScaffold>
    </div>
  );
}

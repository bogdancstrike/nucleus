import { Button, Card, List } from "antd";

import { ApiError } from "@/api/client";
import { FailureAlert } from "@/components/FailureAlert";
import { PageHeader } from "@/components/PageHeader";

export default function ErrorPageTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title="Orders" subtitle="The ledger, newest first" />
      <FailureAlert
        error={new ApiError(500, { error: "demo", message: "The database did not answer in time." }, "b7f2c1a9-demo")}
        titles={{ failed: "The orders could not be loaded" }}
        onRetry={() => undefined}
      />
      <Card title="While it is down">
        <List size="small" dataSource={[
          "Your other pages still work — dashboards and reports keep their last results.",
          "Quote the reference above to support; it finds the exact request in the logs.",
          "System health shows whether this is one page or the whole database.",
        ]} renderItem={(line) => <List.Item>{line}</List.Item>} />
        <Button href="/admin/health">Open system health</Button>
      </Card>
    </div>
  );
}

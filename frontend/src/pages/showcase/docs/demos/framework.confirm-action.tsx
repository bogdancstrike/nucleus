import { Space } from "antd";

import { ConfirmAction } from "@/framework";

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

export default function FrameworkConfirmAction() {
  return (
    <Space wrap>
      <ConfirmAction danger title="Delete this view?" description="Anyone it is shared with loses it." action={() => wait(800)} success="View deleted">
        Delete
      </ConfirmAction>
      <ConfirmAction title="Run the export now?" action={() => wait(600).then(() => Promise.reject(new Error("The worker is offline")))} failure="Could not start the export">
        Run now (fails)
      </ConfirmAction>
      <ConfirmAction skipConfirm action={() => wait(500)} success="Refreshed">
        Refresh — no question
      </ConfirmAction>
    </Space>
  );
}

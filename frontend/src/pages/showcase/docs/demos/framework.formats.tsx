import { Descriptions } from "antd";

import { DateValue, Money, NumberValue } from "@/framework";

const anHourAgo = new Date(Date.now() - 3_600_000).toISOString();

export default function FrameworkFormats() {
  return (
    <Descriptions size="small" column={2} bordered>
      <Descriptions.Item label="Money">
        <Money value={1234.5} />
      </Descriptions.Item>
      <Descriptions.Item label="Compact (hover)">
        <Money value={1_450_000} compact />
      </Descriptions.Item>
      <Descriptions.Item label="Other currency">
        <Money value={1200} currency="CHF" />
      </Descriptions.Item>
      <Descriptions.Item label="Percent">
        <NumberValue value={0.426} percent digits={1} />
      </Descriptions.Item>
      <Descriptions.Item label="Number">
        <NumberValue value={1234567} />
      </Descriptions.Item>
      <Descriptions.Item label="No value">
        <NumberValue value={null} />
      </Descriptions.Item>
      <Descriptions.Item label="Date">
        <DateValue value={anHourAgo} />
      </Descriptions.Item>
      <Descriptions.Item label="Relative (hover)">
        <DateValue value={anHourAgo} mode="relative" />
      </Descriptions.Item>
    </Descriptions>
  );
}

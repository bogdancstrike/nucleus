import { Select, Typography } from "antd";

import type { Collection } from "@/api/knowledge";

const { Text } = Typography;

/**
 * Which collections a question is answered from: always the one the
 * conversation belongs to, and any others the reader adds. Only collections
 * with at least one document read are offered, since the rest cannot answer.
 */
export function ScopePicker({
  current,
  others,
  value,
  onChange,
}: {
  current: Collection;
  others: Collection[];
  value: string[];
  onChange: (ids: string[]) => void;
}) {
  const options = others
    .filter((item) => item.id !== current.id && item.counts.ready > 0)
    .map((item) => ({ value: item.id, label: item.name }));
  if (!options.length) return null;
  return (
    <div className="nx-kn-scope" data-testid="ask-scope">
      <Text type="secondary" className="nx-kn-scope-label">
        Answer from {current.name}
        {value.length ? " and" : ", or add"}
      </Text>
      <Select
        mode="multiple"
        size="small"
        allowClear
        value={value}
        onChange={onChange}
        options={options}
        placeholder="other collections"
        maxTagCount="responsive"
        className="nx-kn-scope-select"
        aria-label="Also answer from"
        data-testid="ask-scope-select"
      />
    </div>
  );
}

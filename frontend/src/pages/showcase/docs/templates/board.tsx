import { Button, Card, Dropdown, Tag } from "antd";
import { MoreOutlined, PlusOutlined } from "@ant-design/icons";

import { PageHeader } from "@/components/PageHeader";
import { PersonAvatar } from "@/components/PersonAvatar";
import { Money } from "@/framework";

const LANES = [
  { name: "Qualified", deals: [{ name: "Northwind DACH renewal", value: 402_100, who: "MM", close: "Jan" }, { name: "Firefly Logistics", value: 64_000, who: "OO", close: "Feb" }] },
  { name: "Proposal", deals: [{ name: "Halcyon expansion", value: 310_000, who: "AA", close: "Jan" }] },
  { name: "Negotiation", deals: [{ name: "Cobalt Partners", value: 88_400, who: "OO", close: "Dec" }, { name: "Lumen Retail", value: 22_900, who: "LH", close: "Dec" }] },
  { name: "Won", deals: [{ name: "Aster Health", value: 145_000, who: "MM", close: "Nov" }] },
];
const STAGES = LANES.map((lane) => lane.name);

export default function BoardTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title={<>Sales <em>pipeline</em></>} subtitle="Each stage totals what it is worth · move a deal from its menu or by dragging" actions={<Button type="primary" icon={<PlusOutlined />}>New deal</Button>} />
      <div className="nx-doc-board">
        {LANES.map((lane) => (
          <Card key={lane.name} size="small" title={`${lane.name} · ${lane.deals.length}`} extra={<Money value={lane.deals.reduce((sum, deal) => sum + deal.value, 0)} currency="EUR" />}>
            <div className="nx-doc-col">
              {lane.deals.map((deal) => (
                <div key={deal.name} className="nx-doc-kcard">
                  <b>{deal.name}</b>
                  <div><Money value={deal.value} currency="EUR" /> · closes {deal.close}</div>
                  <div>
                    <PersonAvatar initials={deal.who} size="small" /> <Tag bordered={false}>{lane.name}</Tag>
                    <Dropdown menu={{ items: STAGES.filter((s) => s !== lane.name).map((s) => ({ key: s, label: `Move to ${s}` })) }}>
                      <Button type="text" icon={<MoreOutlined />} aria-label={`Move ${deal.name}`} />
                    </Dropdown>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

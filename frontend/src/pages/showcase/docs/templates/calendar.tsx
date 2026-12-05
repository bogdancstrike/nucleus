import { Button, Card, Col, DatePicker, Form, Input, List, Modal, Row, Segmented } from "antd";
import { PlusOutlined } from "@ant-design/icons";
import { useMemo, useState } from "react";

import type { CalendarOccurrence } from "@/api/calendar";
import { MonthGrid } from "@/components/calendar/MonthGrid";
import { PageHeader } from "@/components/PageHeader";
import { addDays, isoDay, monthGrid, startOfDay, titleFor } from "@/lib/calendarGrid";
import { ACCENT, SEMANTIC } from "@/theme/tokens";

function occurrence(title: string, day: Date, hour: number, color: string, category: string): CalendarOccurrence {
  const start = new Date(day);
  start.setHours(hour, 0, 0, 0);
  return {
    id: `${title}:${isoDay(day)}`, event_id: title, title, description: null, category, status: "CONFIRMED", location: null,
    starts_at: start.toISOString(), ends_at: new Date(start.getTime() + 3_600_000).toISOString(), all_day: false, organizer: { id: null, name: "Mara Manager" },
    project_id: null, task_id: null, participants: [], recurrence: null, recurrence_until: null, recurrence_text: "",
    reminder_minutes: null, color, involves_me: true, my_response: "ACCEPTED", can_edit: true,
    day: isoDay(day), minutes: 60, is_occurrence: false, clashes_with: [],
  };
}

function useSampleMonth() {
  const today = startOfDay(new Date());
  const key = today.getTime();
  const days = useMemo(() => monthGrid(new Date(key)), [key]);
  const items = useMemo(() => {
    const at = new Date(key);
    return [
      occurrence("Stand-up", at, 9, ACCENT[500], "MEETING"),
      occurrence("Design review", addDays(at, 1), 14, SEMANTIC.info, "MEETING"),
      occurrence("Northwind renewal", addDays(at, 3), 11, SEMANTIC.success, "DEADLINE"),
      occurrence("Sprint planning", addDays(at, 7), 10, ACCENT[500], "MEETING"),
      occurrence("Release 4.2", addDays(at, -4), 16, SEMANTIC.danger, "DEADLINE"),
    ];
  }, [key]);
  return { today, days, items };
}

export default function CalendarTemplate() {
  const { today, days, items } = useSampleMonth();
  const [creating, setCreating] = useState(false);
  const agenda = items.filter((item) => new Date(item.starts_at ?? 0) >= today).sort((a, b) => (a.starts_at ?? "").localeCompare(b.starts_at ?? ""));
  return (
    <div className="nx-ad">
      <PageHeader
        title={titleFor("month", today)}
        subtitle="Your meetings, deadlines and time off"
        actions={<><Segmented aria-label="View" options={["Month", "Week", "Day"]} /><Button type="primary" icon={<PlusOutlined />} onClick={() => setCreating(true)}>New event</Button></>}
      />
      <Row gutter={[14, 14]}>
        <Col xs={24} xl={17}>
          <Card className="nx-ad-panel"><MonthGrid days={days} anchor={today} items={items} onOpen={() => undefined} onOpenDay={() => setCreating(true)} /></Card>
        </Col>
        <Col xs={24} xl={7}>
          <Card title="Coming up">
            <List size="small" dataSource={agenda} renderItem={(item) => (
              <List.Item>
                <List.Item.Meta title={item.title} description={new Date(item.starts_at ?? 0).toLocaleString(undefined, { weekday: "short", day: "numeric", hour: "2-digit", minute: "2-digit" })} />
              </List.Item>
            )} />
          </Card>
        </Col>
      </Row>
      <Modal title="New event" open={creating} okText="Create" onOk={() => setCreating(false)} onCancel={() => setCreating(false)}>
        <Form layout="vertical">
          <Form.Item label="What" name="title" rules={[{ required: true }]}><Input placeholder="Northwind renewal call" /></Form.Item>
          <Form.Item label="When" name="when" rules={[{ required: true }]}><DatePicker.RangePicker showTime /></Form.Item>
        </Form>
      </Modal>
    </div>
  );
}

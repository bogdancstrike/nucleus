import { useMemo } from "react";

import type { CalendarOccurrence } from "@/api/calendar";
import { MonthGrid } from "@/components/calendar/MonthGrid";
import { PageHeader } from "@/components/PageHeader";
import { addDays, isoDay, monthGrid, startOfDay, titleFor } from "@/lib/calendarGrid";
import { ACCENT, SEMANTIC } from "@/theme/tokens";

import { PreviewStage } from "./PreviewStage";

function occurrence(title: string, day: Date, hour: number, color: string, category: string): CalendarOccurrence {
  const start = new Date(day);
  start.setHours(hour, 0, 0, 0);
  const end = new Date(start.getTime() + 60 * 60 * 1000);
  return {
    id: `${title}:${isoDay(day)}`, event_id: title, title, description: null, category, status: "CONFIRMED", location: null,
    starts_at: start.toISOString(), ends_at: end.toISOString(), all_day: false, organizer: { id: null, name: "Mara Manager" },
    project_id: null, task_id: null, participants: [], recurrence: null, recurrence_until: null, recurrence_text: "",
    reminder_minutes: null, color, involves_me: true, my_response: "ACCEPTED", can_edit: false,
    day: isoDay(day), minutes: 60, is_occurrence: false, clashes_with: [],
  };
}

/** The calendar: the real month grid, sample events on their days. */
export default function CalendarPreview() {
  const today = startOfDay(new Date());
  const days = useMemo(() => monthGrid(today), [today.getTime()]); // eslint-disable-line react-hooks/exhaustive-deps
  const items = useMemo(() => [
    occurrence("Stand-up", today, 9, ACCENT[500], "MEETING"),
    occurrence("Design review", addDays(today, 1), 14, SEMANTIC.info, "MEETING"),
    occurrence("Northwind renewal", addDays(today, 3), 11, SEMANTIC.success, "DEADLINE"),
    occurrence("Sprint planning", addDays(today, 7), 10, ACCENT[500], "MEETING"),
    occurrence("Release 4.2", addDays(today, -4), 16, SEMANTIC.danger, "DEADLINE"),
  ], [today.getTime()]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <PreviewStage>
      <PageHeader title={titleFor("month", today)} subtitle="Calendar · 5 events this month" />
      <MonthGrid days={days} anchor={today} items={items} onOpen={() => undefined} onOpenDay={() => undefined} />
    </PreviewStage>
  );
}

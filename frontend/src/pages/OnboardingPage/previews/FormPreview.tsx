import { Card } from "antd";

import type { FormField } from "@/api/forms";
import { PageHeader } from "@/components/PageHeader";
import { FormRenderer } from "@/components/decisions/FormRenderer";

import { PreviewStage } from "./PreviewStage";

const FIELDS: FormField[] = [
  { id: "name", type: "text", label: "Your name", required: true, placeholder: "Ada Lovelace" },
  { id: "email", type: "email", label: "Work email", required: true },
  { id: "topic", type: "select", label: "What is it about?", options: ["Billing", "A bug", "A feature idea"], required: true },
  { id: "details", type: "textarea", label: "Tell us more", help: "Screenshots help — attach them on the next page." },
  { id: "rating", type: "rating", label: "How urgent is it?", max: 5 },
];

/** A published form, drawn by the real form renderer. */
export default function FormPreview() {
  return (
    <PreviewStage width={760}>
      <PageHeader title={<>Support <em>request</em></>} subtitle="Form · public link · 128 answers this month" />
      <Card size="small" className="nu-block">
        <FormRenderer fields={FIELDS} submitLabel="Send" onSubmit={() => undefined} />
      </Card>
    </PreviewStage>
  );
}

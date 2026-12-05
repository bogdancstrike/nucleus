import { Button, Card, Descriptions, Form, Input, InputNumber, Result, Select, Steps } from "antd";
import { useState } from "react";

import { PageHeader } from "@/components/PageHeader";
import { useUrlParam } from "@/framework";

// Each step names the fields it validates before the reader may go on.
const STEPS = [
  { title: "Company", fields: ["name", "vat"] },
  { title: "Contact", fields: ["contact", "email"] },
  { title: "Plan", fields: ["plan", "seats"] },
  { title: "Review", fields: [] },
];

function StepFields({ step }: { step: number }) {
  if (step === 0) return (<>
    <Form.Item label="Company name" name="name" rules={[{ required: true, message: "Name the company" }]}><Input placeholder="Northwind DACH" /></Form.Item>
    <Form.Item label="VAT number" name="vat" rules={[{ pattern: /^[A-Z]{2}\d{8,12}$/, message: "Two letters then 8–12 digits, e.g. DE811907980" }]}><Input /></Form.Item>
  </>);
  if (step === 1) return (<>
    <Form.Item label="Contact person" name="contact" rules={[{ required: true }]}><Input /></Form.Item>
    <Form.Item label="Work email" name="email" rules={[{ required: true, type: "email", message: "A work email, so the invoice reaches someone" }]}><Input /></Form.Item>
  </>);
  if (step === 2) return (<>
    <Form.Item label="Plan" name="plan" rules={[{ required: true }]}><Select options={["Team", "Business", "Enterprise"].map((value) => ({ value }))} /></Form.Item>
    <Form.Item label="Seats" name="seats" rules={[{ required: true, type: "number", min: 1, max: 500 }]}><InputNumber min={1} /></Form.Item>
  </>);
  return null;
}

export default function MultiStepFormTemplate() {
  const [form] = Form.useForm();
  // The step is in the address, so Back goes to the previous step rather than leaving.
  const [raw, setRaw] = useUrlParam<string>("step", { fallback: "0" });
  const step = Math.min(Number(raw) || 0, STEPS.length - 1);
  const [done, setDone] = useState(false);
  const next = async () => {
    await form.validateFields(STEPS[step]!.fields);
    setRaw(String(step + 1));
  };
  if (done) return <Result status="success" title="Northwind DACH is set up" subTitle="The contact has an invitation in their inbox." />;
  const values = form.getFieldsValue(true) as Record<string, string | number | undefined>;
  return (
    <div className="nx-ad">
      <PageHeader title={<>New <em>customer</em></>} subtitle="Four short steps — nothing is saved until the last" onBack={() => window.history.back()} />
      <Steps current={step} items={STEPS.map((s) => ({ title: s.title }))} />
      <Card>
        <Form form={form} layout="vertical" preserve initialValues={{ name: "Northwind DACH", plan: "Business", seats: 25 }}>
          <StepFields step={step} />
          {step === 3 && (
            <Descriptions column={1} size="small" bordered items={["name", "vat", "contact", "email", "plan", "seats"].map((key) => ({ key, label: key, children: String(values[key] ?? "—") }))} />
          )}
        </Form>
        <div className="nx-ad-bar">
          <Button disabled={step === 0} onClick={() => setRaw(String(step - 1))}>Back</Button>
          {step < 3 ? <Button type="primary" onClick={() => void next()}>Next</Button> : <Button type="primary" onClick={() => setDone(true)}>Create customer</Button>}
        </div>
      </Card>
    </div>
  );
}

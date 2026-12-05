import { Alert, Button, Card, Col, DatePicker, Form, Input, InputNumber, Row, Select, Space } from "antd";

import { PageHeader } from "@/components/PageHeader";

export default function FormPageTemplate() {
  return (
    <div className="nx-ad">
      <PageHeader title="New project" subtitle="Only the name is needed now — everything else can be filled in later" onBack={() => window.history.back()} />
      <Card>
        <Form layout="vertical" requiredMark="optional" initialValues={{ phase: "discovery", budget: 40_000 }}>
          <Row gutter={14}>
            <Col xs={24} md={12}>
              <Form.Item label="Name" name="name" rules={[{ required: true, message: "A project needs a name" }]}><Input placeholder="Self-service portal" /></Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="Phase" name="phase"><Select options={["discovery", "design", "build", "rollout"].map((value) => ({ value, label: value }))} /></Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="Owner" name="owner"><Select placeholder="Pick a person" options={[{ value: "MM", label: "Mara Manager" }, { value: "OO", label: "Otto Operator" }]} /></Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="Due" name="due"><DatePicker style={{ width: "100%" }} /></Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="Budget" name="budget" extra="In euros, excluding VAT."><InputNumber min={0} step={1000} style={{ width: "100%" }} /></Form.Item>
            </Col>
            <Col xs={24}>
              <Form.Item label="What it is for" name="goal"><Input.TextArea autoSize={{ minRows: 3 }} placeholder="One or two sentences someone new could read" /></Form.Item>
            </Col>
          </Row>
          <Alert type="info" showIcon message="The team is invited when the project is created; they get one email." />
          <Space>
            <Button type="primary" htmlType="submit">Create project</Button>
            <Button onClick={() => window.history.back()}>Cancel</Button>
          </Space>
        </Form>
      </Card>
    </div>
  );
}

import { Button, Form, Input } from "antd";
import { useState } from "react";

import { ApiError } from "@/api/client";
import { FormDrawer } from "@/framework";

interface Link { title: string; url: string }

/** A stand-in for a mutation: the server refuses an unsafe link on its field. */
async function save(values: Link) {
  await new Promise((resolve) => setTimeout(resolve, 500));
  if (values.url.startsWith("javascript:")) {
    throw new ApiError(400, { error: "invalid", message: "That link is not safe to open", details: { field: "link.url" } }, "demo-2");
  }
}

export default function FrameworkFormDrawer() {
  const [open, setOpen] = useState(false);
  return (
    <>
      <Button type="primary" onClick={() => setOpen(true)}>Add a link</Button>
      {/* Type, then press Esc: it asks before discarding. Try javascript:alert(1) as the URL. */}
      <FormDrawer<Link> open={open} onClose={() => setOpen(false)} title="Add a link" what="link" initialValues={{ title: "Runbook" }} onSubmit={save} success="Link added">
        <Form.Item name="title" label="Title" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item name="url" label="URL" rules={[{ required: true }]}>
          <Input placeholder="https://" />
        </Form.Item>
      </FormDrawer>
    </>
  );
}

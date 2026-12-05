/**
 * A project's name and instructions (§41), opened from the address
 * (`?panel=project`) so Back closes it. The instructions are added after the
 * reader's own in every conversation filed in the project — "this is the Q4
 * board pack; figures in EUR; cite the ticket numbers".
 *
 * It asks before discarding: instructions are a paragraph somebody wrote.
 */
import { Button, Drawer, Form, Input, Space, Typography } from "antd";
import { useEffect } from "react";

import { LIBRARY_LIMITS, type AssistantProject } from "@/api/assistantLibrary";
import { useDiscardGuard } from "@/hooks/useDiscardGuard";

import type { ProjectsData } from "./useProjects";

interface Values {
  name: string;
  instructions: string;
}

export function ProjectDrawer({
  open,
  project,
  data,
  onClose,
}: {
  open: boolean;
  project: AssistantProject | null;
  data: ProjectsData;
  onClose: () => void;
}) {
  const [form] = Form.useForm<Values>();
  const { touch, settled, requestClose } = useDiscardGuard({ close: onClose, what: "project" });

  useEffect(() => {
    if (open && project) form.setFieldsValue({ name: project.name, instructions: project.instructions });
  }, [open, project, form]);

  const save = async (values: Values) => {
    if (!project) return;
    await data.update.mutateAsync({ id: project.id, name: values.name.trim(), instructions: values.instructions.trim() });
    settled();
    onClose();
  };

  return (
    <Drawer
      open={open}
      onClose={requestClose}
      title={project ? `Project: ${project.name}` : "Project"}
      width={480}
      data-testid="assistant-project-drawer"
      footer={
        <Space>
          <Button onClick={requestClose}>Cancel</Button>
          <Button type="primary" disabled={!project} loading={data.update.isPending} onClick={() => void form.submit()} data-testid="project-save">
            Save
          </Button>
        </Space>
      }
    >
      {!project && <Typography.Paragraph className="nx-ai-muted">Choose a project in the list first.</Typography.Paragraph>}
      {project && (
        <Form form={form} layout="vertical" requiredMark={false} onValuesChange={touch} onFinish={(values) => void save(values)}>
          <Form.Item name="name" label="Name" rules={[{ required: true, whitespace: true, message: "A project needs a name." }]}>
            <Input maxLength={LIBRARY_LIMITS.name} aria-label="Project name" />
          </Form.Item>
          <Form.Item
            name="instructions"
            label="Instructions"
            extra="Added after your own instructions in every conversation in this project."
          >
            <Input.TextArea
              aria-label="Project instructions"
              maxLength={LIBRARY_LIMITS.text}
              showCount
              autoSize={{ minRows: 6, maxRows: 16 }}
              placeholder="This is the Q4 board pack. Show money in EUR and cite ticket numbers."
            />
          </Form.Item>
          <Typography.Paragraph className="nx-ai-muted">
            {project.conversation_count} conversation{project.conversation_count === 1 ? "" : "s"} in this project.
          </Typography.Paragraph>
        </Form>
      )}
    </Drawer>
  );
}

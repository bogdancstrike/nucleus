/**
 * Saving a prompt, or changing one (§41): a title to find it by and the text
 * that goes into the composer when it is chosen. Opened from the composer with
 * what was typed, or from the settings drawer on a saved one.
 *
 * It asks before discarding: a prompt worth saving is usually a paragraph.
 */
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { App, Button, Form, Input, Modal, Space } from "antd";

import { LIBRARY_LIMITS, libraryApi, type SavedPrompt } from "@/api/assistantLibrary";
import { ApiError } from "@/api/client";
import { useDiscardGuard } from "@/hooks/useDiscardGuard";
import { queryKeys } from "@/lib/queryKeys";

interface Values {
  title: string;
  text: string;
}

/** A title from the text's first line, for a prompt saved straight from the composer. */
export const titleFrom = (text: string) => {
  const line = text.trim().split("\n")[0] ?? "";
  return line.length > 60 ? `${line.slice(0, 57).trimEnd()}…` : line;
};

export function PromptModal({
  open,
  prompt,
  text = "",
  onClose,
}: {
  open: boolean;
  /** The saved prompt being changed; none for a new one. */
  prompt?: SavedPrompt | null;
  /** A new prompt's text, from the composer. */
  text?: string;
  onClose: () => void;
}) {
  const [form] = Form.useForm<Values>();
  const { message } = App.useApp();
  const queryClient = useQueryClient();
  const { touch, settled, requestClose } = useDiscardGuard({ close: onClose, what: "prompt" });

  const save = useMutation({
    mutationFn: (values: Values) =>
      prompt ? libraryApi.updatePrompt(prompt.id, values) : libraryApi.createPrompt(values),
    onSuccess: async (saved) => {
      message.success(prompt ? `“${saved.title}” saved` : `Saved as “${saved.title}”`);
      settled();
      onClose();
      await queryClient.invalidateQueries({ queryKey: queryKeys.assistantPrompts() });
    },
    onError: (error) =>
      void message.error(error instanceof ApiError ? error.message : "That prompt could not be saved."),
  });

  return (
    <Modal
      open={open}
      title={prompt ? "Edit saved prompt" : "Save as prompt"}
      onCancel={requestClose}
      afterOpenChange={(opened) => {
        if (opened) form.setFieldsValue(prompt ? { title: prompt.title, text: prompt.text } : { title: titleFrom(text), text });
      }}
      data-testid="prompt-modal"
      footer={
        <Space>
          <Button onClick={requestClose}>Cancel</Button>
          <Button type="primary" loading={save.isPending} onClick={() => void form.submit()} data-testid="prompt-save">
            {prompt ? "Save changes" : "Save prompt"}
          </Button>
        </Space>
      }
    >
      <Form form={form} layout="vertical" requiredMark={false} onValuesChange={touch} onFinish={(values) => save.mutate(values)}>
        <Form.Item name="title" label="Title" rules={[{ required: true, whitespace: true, message: "Give it a title to find it by." }]}>
          <Input maxLength={LIBRARY_LIMITS.name} aria-label="Title" />
        </Form.Item>
        <Form.Item name="text" label="Prompt" rules={[{ required: true, whitespace: true, message: "Write the prompt first." }]}>
          <Input.TextArea maxLength={LIBRARY_LIMITS.text} showCount autoSize={{ minRows: 3, maxRows: 10 }} aria-label="Prompt" />
        </Form.Item>
      </Form>
    </Modal>
  );
}

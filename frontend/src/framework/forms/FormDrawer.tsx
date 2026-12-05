import { App as AntApp, Button, Drawer, Form, Space, type FormInstance } from "antd";
import { useEffect, useState, type ReactNode } from "react";

import { useDiscardGuard } from "@/hooks/useDiscardGuard";
import { errorText } from "@/lib/errors";
import { placeServerFieldError } from "@/lib/serverFieldError";

export interface FormDrawerProps<V extends object> {
  open: boolean;
  /** Called when the drawer should go — after a save, or a confirmed discard. */
  onClose: () => void;
  title: ReactNode;
  /** The subject, for "This ticket has edits that have not been saved." One noun phrase, lower case. */
  what: string;
  /** The values the form opens with; reapplied each time it opens. */
  initialValues?: Partial<V>;
  /** Save. A rejection that names a field puts the message on that field; any other shows a toast. */
  onSubmit: (values: V) => Promise<unknown>;
  /** The toast after a successful save; none when omitted. */
  success?: ReactNode;
  /** The save button's label. */
  submitText?: ReactNode;
  /** The form's fields. */
  children: ReactNode;
  /** Your own form instance, to read or set values from outside. */
  form?: FormInstance<V>;
  width?: number;
}

/**
 * A form in a side drawer that does not lose work and says what was wrong
 * where it was wrong.
 *
 * ```tsx
 * <FormDrawer open={open} onClose={close} title="New ticket" what="ticket" onSubmit={(v) => create.mutateAsync(v)} success="Ticket created">
 *   <Form.Item name="title" label="Title" rules={[{ required: true }]}><Input /></Form.Item>
 * </FormDrawer>
 * ```
 *
 * - Closing with unsaved edits — the X, Cancel, Esc, a click outside — asks
 *   first (`useDiscardGuard`); closing after a save asks nothing.
 * - The server's `400 {details: {field}}` lands on the field it names, next
 *   to the value to fix, not only in a toast.
 * - Save stays busy until the server answers, so it cannot be sent twice.
 */
export function FormDrawer<V extends object>({ open, onClose, title, what, initialValues, onSubmit, success, submitText = "Save", children, form: given, width = 480 }: FormDrawerProps<V>) {
  const [own] = Form.useForm<V>();
  const form = given ?? own;
  const { message } = AntApp.useApp();
  const [busy, setBusy] = useState(false);
  const guard = useDiscardGuard({ close: onClose, what });

  useEffect(() => {
    if (!open) return;
    form.resetFields();
    if (initialValues) form.setFieldsValue(initialValues as Parameters<typeof form.setFieldsValue>[0]);
    guard.settled();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  const submit = async (values: V) => {
    setBusy(true);
    try {
      await onSubmit(values);
      guard.settled();
      if (success) void message.success(success);
      onClose();
    } catch (error) {
      const names = Object.keys(form.getFieldsValue(true) as object);
      if (!placeServerFieldError(form, error, names)) void message.error(errorText(error, { action: "save this" }));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Drawer
      open={open}
      title={title}
      width={width}
      onClose={guard.requestClose}
      destroyOnHidden
      footer={
        <Space style={{ justifyContent: "flex-end", width: "100%" }}>
          <Button onClick={guard.requestClose}>Cancel</Button>
          <Button type="primary" loading={busy} onClick={() => form.submit()}>
            {submitText}
          </Button>
        </Space>
      }
    >
      <Form<V> form={form} layout="vertical" onFinish={submit} onValuesChange={guard.touch} requiredMark="optional">
        {children}
      </Form>
    </Drawer>
  );
}

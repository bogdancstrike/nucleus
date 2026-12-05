import { Alert, Button, Modal } from "antd";
import { useState } from "react";

import type { FormDetail } from "@/api/forms";
import { FormRenderer } from "@/components/decisions/FormRenderer";
import { NxIcon, NxLogo } from "@/components/NxIcon";

/**
 * The form as the people answering it will see it — the unsaved draft, drawn
 * by the same renderer and in the same card as the public page, so conditions,
 * required fields and the submit label can be tried before anything is saved
 * or published. Submitting validates and stops there: nothing is sent.
 */
export function FormPreview({ draft, open, onClose }: { draft: FormDetail; open: boolean; onClose: () => void }) {
  const [tried, setTried] = useState<Record<string, unknown> | null>(null);
  const close = () => {
    setTried(null);
    onClose();
  };
  const answered = tried ? Object.keys(tried).length : 0;
  return (
    <Modal
      open={open}
      onCancel={close}
      footer={null}
      width={680}
      destroyOnClose
      title="Preview"
      className="nx-td-preview"
    >
      <div data-testid="form-preview">
        <Alert
          type="info"
          showIcon
          message="This is the unsaved draft. Answers you submit here are checked, not sent."
          style={{ marginBottom: 16 }}
        />
        <div className="nx-td-public-card nx-td-preview-card">
          <div className="nx-td-public-brand"><NxLogo size={30} /> Nucleus</div>
          {tried ? (
            <div className="nx-td-done" data-testid="form-preview-done">
              <div className="nx-td-done-mark"><NxIcon name="check" size={30} stroke={2.4} /></div>
              <h1 className="nx-td-public-title">Thank you</h1>
              <p className="nx-td-public-lede">{draft.settings.confirmation || "Thanks — we have your answers."}</p>
              <p className="nx-td-faint">
                {answered} answer{answered === 1 ? "" : "s"} passed the form&apos;s checks. Nothing was sent.
              </p>
              <Button onClick={() => setTried(null)}>Try again</Button>
            </div>
          ) : (
            <>
              <h1 className="nx-td-public-title">{draft.name || "Untitled form"}</h1>
              {draft.description && <p className="nx-td-public-lede">{draft.description}</p>}
              {draft.fields.length ? (
                <FormRenderer
                  fields={draft.fields}
                  submitLabel={draft.settings.submit_label}
                  onSubmit={(answers) => setTried(answers)}
                />
              ) : (
                <p className="nx-td-faint">Drag fields onto the canvas to see them here.</p>
              )}
            </>
          )}
          <p className="nx-td-public-foot">Powered by Nucleus · Your answers go straight to the team that handles them.</p>
        </div>
      </div>
    </Modal>
  );
}

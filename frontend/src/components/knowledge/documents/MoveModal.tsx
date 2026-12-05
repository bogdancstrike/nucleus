import { useState } from "react";
import { Alert, Modal, Select, Typography } from "antd";
import { Link } from "react-router-dom";

import type { Collection, KnowledgeDocument } from "@/api/knowledge";

import type { MoveConflict } from "./useDocumentActions";

const { Text } = Typography;

/**
 * Where to move a document: the other collections the reader may add to. Its
 * passages go with it, so it can be asked there at once. When the target
 * already holds the same file, the dialog stays open and says so, with a link
 * to that copy.
 */
export function MoveModal({
  document,
  targets,
  saving,
  conflict,
  onTarget,
  onClose,
  onMove,
}: {
  document: KnowledgeDocument | null;
  targets: Collection[];
  saving: boolean;
  /** The target already has this file (409). */
  conflict?: MoveConflict | null;
  /** A different target was chosen: the last conflict no longer applies. */
  onTarget?: () => void;
  onClose: () => void;
  onMove: (to: Collection) => void;
}) {
  const [target, setTarget] = useState<string | null>(null);
  const chosen = targets.find((item) => item.id === target) ?? null;
  return (
    <Modal
      open={document !== null}
      title={document ? `Move ${document.file.name}` : "Move"}
      okText="Move"
      okButtonProps={{ disabled: !chosen, loading: saving, ...{ "data-testid": "move-confirm" } }}
      onOk={() => chosen && onMove(chosen)}
      onCancel={onClose}
      afterClose={() => setTarget(null)}
      destroyOnHidden
    >
      <Select
        className="nx-kn-move-select"
        value={target ?? undefined}
        onChange={(value: string) => {
          setTarget(value);
          onTarget?.();
        }}
        placeholder="Choose a collection"
        aria-label="Move to"
        options={targets.map((item) => ({ value: item.id, label: item.name }))}
        data-testid="move-target"
      />
      <Text type="secondary" className="nx-kn-move-note">
        It leaves this collection with its passages, so it can be asked there straight away. The file itself stays in Files.
      </Text>
      {conflict && (
        <Alert
          type="warning"
          showIcon
          className="nx-kn-move-conflict"
          data-testid="move-conflict"
          message={conflict.text}
          description={
            <>
              Nothing was moved. <Link to={`/ai/documents?collection=${conflict.collectionId}`} onClick={onClose}>Open {conflict.name}</Link> to
              use that copy, or choose another collection.
            </>
          }
        />
      )}
    </Modal>
  );
}

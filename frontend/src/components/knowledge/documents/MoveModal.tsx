import { useState } from "react";
import { Modal, Select, Typography } from "antd";

import type { Collection, KnowledgeDocument } from "@/api/knowledge";

const { Text } = Typography;

/**
 * Where to move a document: the other collections the reader may add to. The
 * note says what a move costs — the file is read again in the new collection,
 * so it can be asked there once that finishes.
 */
export function MoveModal({
  document,
  targets,
  saving,
  onClose,
  onMove,
}: {
  document: KnowledgeDocument | null;
  targets: Collection[];
  saving: boolean;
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
        onChange={setTarget}
        placeholder="Choose a collection"
        aria-label="Move to"
        options={targets.map((item) => ({ value: item.id, label: item.name }))}
        data-testid="move-target"
      />
      <Text type="secondary" className="nx-kn-move-note">
        It leaves this collection and is read again in the one you choose. The file itself stays in Files.
      </Text>
    </Modal>
  );
}

import { Button, Popconfirm, Tooltip, Typography } from "antd";
import { DeleteOutlined, EditOutlined } from "@ant-design/icons";

import type { CollectionDetail } from "@/api/knowledge";
import { KnIcon } from "@/components/icons/KnIcon";

import { SCOPE_LABEL } from "../model";

const { Text } = Typography;

/** A collection's name, audience, owner and readiness, with edit and remove for whoever may. */
export function CollectionHeader({
  collection,
  onEdit,
  onRemove,
}: {
  collection: CollectionDetail;
  onEdit: () => void;
  onRemove: () => void;
}) {
  return (
  <header className="nx-kn-head">
    <span className="nx-kn-head-mark" style={{ background: collection.color }}>
      <KnIcon name="documents" size={18} />
    </span>
    <div className="nx-kn-head-text">
      <h2 className="nx-kn-title" data-testid="collection-title">
        {collection.name}
      </h2>
      <Text type="secondary" className="nx-kn-sub">
        {[
          SCOPE_LABEL[collection.scope],
          collection.owner.name ? `owned by ${collection.owner.name}` : null,
          `${collection.counts.ready} of ${collection.counts.documents} documents ready`,
        ]
          .filter(Boolean)
          .join(" · ")}
      </Text>
      {collection.description && (
        <Text className="nx-kn-desc">{collection.description}</Text>
      )}
    </div>
    {collection.can_edit && (
      <div className="nx-kn-head-actions">
        <Tooltip title="Edit name and audience">
          <Button
            shape="circle"
            icon={<EditOutlined />}
            aria-label="Edit collection"
            onClick={onEdit}
            data-testid="collection-edit"
          />
        </Tooltip>
        <Popconfirm
          title="Remove this collection?"
          description="Its conversations go with it; the files stay in Files."
          okText="Remove"
          onConfirm={onRemove}
        >
          <Button
            shape="circle"
            danger
            icon={<DeleteOutlined />}
            aria-label="Remove collection"
          />
        </Popconfirm>
      </div>
    )}
  </header>
  );
}

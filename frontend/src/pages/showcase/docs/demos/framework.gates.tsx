import { Button, Tag } from "antd";

import { FeatureRequired, PermissionRequired, RoleRequired } from "@/framework";

export default function FrameworkGates() {
  return (
    <div className="nx-doc-col">
      {/* Your role is an administrator, so this shows. */}
      <RoleRequired roles={["ADMINISTRATOR", "MANAGER"]} fallback={<Tag>Managers only</Tag>}>
        <Button type="primary">Team settings</Button>
      </RoleRequired>
      {/* No reader holds this permission: the fallback is drawn instead. */}
      <PermissionRequired permissions="demo.never-granted" fallback={<Tag>Your role cannot delete records</Tag>}>
        <Button danger>Delete records</Button>
      </PermissionRequired>
      {/* Any of several — or match="all" for every one. */}
      <PermissionRequired permissions={["records.view", "demo.never-granted"]}>
        <Button>Open the records</Button>
      </PermissionRequired>
      <FeatureRequired features="saved-views" fallback={<Tag>Saved views are switched off</Tag>}>
        <Button>Save this view</Button>
      </FeatureRequired>
    </div>
  );
}

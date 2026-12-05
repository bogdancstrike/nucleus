import AdminHomePage from "@/pages/admin/AdminHomePage";

import { FixedQueries } from "./FixedQueries";
import { PreviewStage } from "./PreviewStage";

/** Administration: the real admin home — its area map, filtered to what this reader may open. */
export default function AdminPreview() {
  return (
    <FixedQueries data={[]}>
      <PreviewStage>
        <AdminHomePage />
      </PreviewStage>
    </FixedQueries>
  );
}

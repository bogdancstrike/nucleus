import { Route, Routes } from "react-router-dom";

import { RouteGuard } from "@/framework";

/**
 * In the router it wraps the routes it guards:
 *
 *   <Route element={<RouteGuard permissions="audit.view" />}>
 *     <Route path="admin/audit" element={<AuditExplorerPage />} />
 *   </Route>
 *
 * Here, a route nobody may open, so the refusal shows.
 */
export default function FrameworkRouteGuard() {
  return (
    <div style={{ maxHeight: 360, overflow: "auto" }}>
      <Routes location="/guarded">
        <Route path="/guarded" element={<RouteGuard permissions="demo.never-granted"><div>The page</div></RouteGuard>} />
      </Routes>
    </div>
  );
}

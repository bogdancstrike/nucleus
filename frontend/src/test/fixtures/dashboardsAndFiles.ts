/** Saved dashboards and stored files, with their seeds and resets. */



/**
 * Dashboards and their widgets, in the shape `services/dashboards.py`
 * publishes them (§45, §67).
 *
 * Mutable, because the interesting assertions are about *writing* a layout:
 * adding a widget, dragging one, marking a dashboard home. A fixture that
 * answered the same rows whatever was sent would let a broken save pass.
 */
export const savedDashboards: Record<string, unknown>[] = [];

export const DASHBOARD_KINDS = [
  "ACTIVITY", "ALERTS", "AREA_CHART", "BAR_CHART", "GAUGE", "HEATMAP",
  "KPI", "LINE_CHART", "LIST", "PIE_CHART", "TABLE",
];

export function seedDashboards(): void {
  savedDashboards.length = 0;
  savedDashboards.push(
    {
      id: "dash-1",
      name: "Support desk",
      slug: "support-desk",
      description: "What the desk is carrying today.",
      scope: "PRIVATE",
      icon: null,
      is_home: true,
      is_default: true,
      columns: 12,
      filters: { period: "last_30_days" },
      owner: { id: "user-1", name: "Ada Administrator", email: "admin@nucleus.example" },
      can_edit: true,
      members: [],
      widget_count: 2,
      widget_kinds: ["BAR_CHART", "KPI"],
      created_at: "2026-08-01T09:00:00Z",
      updated_at: "2026-09-04T09:00:00Z",
      widgets: [
        {
          id: "widget-1",
          kind: "KPI",
          title: "Open tickets",
          subtitle: null,
          x: 0, y: 0, width: 3, height: 1, position: 0,
          config: { entity: "ticket", metric: "open" },
        },
        {
          id: "widget-2",
          kind: "BAR_CHART",
          title: "Tickets by severity",
          subtitle: "Last 30 days",
          x: 3, y: 0, width: 6, height: 2, position: 1,
          config: { entity: "ticket", dimension: "severity" },
        },
      ],
    },
    {
      id: "dash-2",
      name: "Delivery health",
      slug: "delivery-health",
      description: null,
      scope: "PUBLIC",
      icon: null,
      is_home: false,
      is_default: false,
      columns: 12,
      filters: {},
      owner: { id: "user-2", name: "Mara Manager", email: "manager@nucleus.example" },
      // Somebody else's: readable, and the controls say so rather than hiding.
      can_edit: false,
      members: [],
      widget_count: 0,
      widget_kinds: [],
      created_at: "2026-08-11T09:00:00Z",
      updated_at: "2026-09-01T09:00:00Z",
      widgets: [],
    },
  );
}

seedDashboards();

export function resetDashboards(): void {
  seedDashboards();
}

export function dashboardById(id: string): Record<string, unknown> {
  return savedDashboards.find((item) => item["id"] === id) ?? savedDashboards[0]!;
}

/**
 * The file library, in the shape `services/files.py` publishes it (§20).
 *
 * Mutable, because what is worth asserting is the *two-phase upload*: a file
 * appears as `UPLOADING` with a URL beside it, and only becomes `READY` when
 * the API has confirmed the object arrived. A fixture that answered `READY`
 * immediately would let a page that skipped the confirmation pass.
 */
export const storedFiles: Record<string, unknown>[] = [];

export const fileFolders = [
  {
    id: "folder-1", name: "Contracts", path: "/contracts", parent_id: null, depth: 0,
    color: null, is_shared: false, file_count: 1, total_bytes: 2048, owner: "Ada Administrator",
  },
  {
    id: "folder-2", name: "Signed", path: "/contracts/signed", parent_id: "folder-1", depth: 1,
    color: null, is_shared: false, file_count: 0, total_bytes: 0, owner: "Ada Administrator",
  },
];

export function seedFiles(): void {
  storedFiles.length = 0;
  storedFiles.push({
    id: "file-1",
    name: "Statement of work 2026-03.pdf",
    extension: "pdf",
    mime_type: "application/pdf",
    kind: "DOCUMENT",
    size_bytes: 2048,
    checksum: "abc123",
    folder_id: "folder-1",
    status: "READY",
    version: 1,
    download_count: 4,
    preview_text: "Statement of work",
    owner: "Ada Administrator",
    created_at: "2026-09-01T09:00:00Z",
    last_accessed_at: "2026-09-04T09:00:00Z",
  });
  // One of each kind the preview pane can show, and one it cannot: the three
  // branches and the refusal are all reachable from a fixture (§20).
  storedFiles.push(
    {
      id: "file-2",
      name: "Floorplan.png",
      extension: "png",
      mime_type: "image/png",
      kind: "IMAGE",
      size_bytes: 51_200,
      checksum: "img123",
      folder_id: "folder-1",
      status: "READY",
      version: 1,
      download_count: 0,
      preview_text: null,
      owner: "Ada Administrator",
      created_at: "2026-09-02T09:00:00Z",
      last_accessed_at: null,
    },
    {
      id: "file-3",
      name: "migration-notes.md",
      extension: "md",
      mime_type: "text/markdown",
      kind: "DOCUMENT",
      size_bytes: 1_024,
      checksum: "txt123",
      folder_id: "folder-1",
      status: "READY",
      version: 1,
      download_count: 1,
      preview_text: null,
      owner: "Mara Manager",
      created_at: "2026-09-03T09:00:00Z",
      last_accessed_at: null,
    },
    {
      id: "file-4",
      name: "Q3 pipeline.xlsx",
      extension: "xlsx",
      mime_type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      kind: "SPREADSHEET",
      size_bytes: 8_192,
      checksum: "xls123",
      folder_id: "folder-1",
      status: "READY",
      version: 1,
      download_count: 2,
      preview_text: null,
      owner: "Ada Administrator",
      created_at: "2026-09-03T10:00:00Z",
      last_accessed_at: null,
    },
  );
}

seedFiles();

export function resetFiles(): void {
  seedFiles();
}

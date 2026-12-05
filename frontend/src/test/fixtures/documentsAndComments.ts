/** Report document shapes, tags, saved documents, record comments, the connection map and the record network. */


/** The paper a document gets when nobody has said — the server's own default. */
export function documentPage(): Record<string, unknown> {
  return {
    size: "A4",
    orientation: "portrait",
    margin_mm: 20,
    header: "",
    footer: "",
    subtitle: "",
    page_numbers: true,
    cover: true,
    accent: "#5b5bd6",
  };
}

/** Everything a document carries but its content, so a stub is one line. */
export function documentShape(id: string, name: string): Record<string, unknown> {
  return {
    id,
    name,
    slug: name.toLowerCase().replace(/\W+/g, "-"),
    description: null,
    scope: "PRIVATE",
    page: documentPage(),
    owner: { id: "user-1", name: "Ada Administrator", email: "admin@nucleus.example" },
    can_edit: true,
    members: [],
    block_count: 2,
    block_kinds: ["HEADING", "TEXT"],
    render_count: 0,
    last_rendered_at: null,
    created_at: "2026-09-01T09:00:00Z",
    updated_at: "2026-09-01T09:00:00Z",
    blocks: [
      { id: "b1", kind: "HEADING", text: "Summary", level: 2 },
      { id: "b2", kind: "TEXT", text: "What this report covers." },
    ],
  };
}

/**
 * Composed report documents, in a store the handlers mutate (§28).
 *
 * Two of them, and the second is somebody else's: "a document you may read and
 * not change" is a state the composer has to draw differently, and a fixture
 * with only your own would never exercise it.
 */
/**
 * The tags on the fixture record, in a store the handlers mutate.
 *
 * A constant would let the picker send one set and draw another and still
 * pass — and since a record write now re-reads every view of the record, the
 * GET that follows a save has to agree with it.
 */
export const recordTags = new Set<string>(["urgent"]);

export const savedDocuments: Record<string, unknown>[] = [
  documentShape("doc-1", "Quarterly review"),
  {
    ...documentShape("doc-2", "Board pack"),
    owner: { id: "user-2", name: "Mara Manager", email: "manager@nucleus.example" },
    can_edit: false,
    scope: "PUBLIC",
  },
];

export const DOCUMENT_SEED = JSON.parse(JSON.stringify(savedDocuments)) as Record<string, unknown>[];

/** Every render request a test provoked, so the payload can be asserted. */
export const renderedDocuments: Record<string, unknown>[] = [];

/**
 * A conversation on the fixture task (§36), in a store the handlers mutate —
 * so "post a comment and see it appear" asserts a round trip rather than a
 * component's own state.
 */
export const recordComments: Record<string, unknown>[] = [
  {
    id: "comment-1",
    resource_type: "task",
    resource_id: "task-1",
    parent_id: null,
    body: "Blocked on the migration script.",
    author: { id: "user-2", name: "Mara Manager", avatar_url: null, job_title: "Delivery lead" },
    mentions: [],
    is_internal: false,
    is_pinned: false,
    edited_at: null,
    created_at: "2026-09-03T10:00:00Z",
    can_edit: false,
  },
  {
    id: "comment-2",
    resource_type: "task",
    resource_id: "task-1",
    parent_id: "comment-1",
    body: "Running it tonight.",
    author: { id: "user-1", name: "Ada Administrator", avatar_url: null, job_title: "Platform" },
    mentions: [],
    is_internal: false,
    is_pinned: false,
    edited_at: null,
    created_at: "2026-09-03T11:00:00Z",
    can_edit: true,
  },
];

export const COMMENT_SEED = JSON.parse(JSON.stringify(recordComments)) as Record<string, unknown>[];

/** Puts the conversation back between tests. */
export function resetComments(): void {
  recordComments.length = 0;
  recordComments.push(...(JSON.parse(JSON.stringify(COMMENT_SEED)) as Record<string, unknown>[]));
}

export const connectionMap = {
  nodes: [
    { key: "ticket", table: "tickets", label: "Tickets", count: 600, explorable: true },
    { key: "customer", table: "customers", label: "Customers", count: 300, explorable: true },
    { key: "order", table: "orders", label: "Orders", count: 800, explorable: true },
    { key: "users", table: "users", label: "Users", count: 150, explorable: false },
  ],
  edges: [
    {
      relation: "customer_id", label: "Customer",
      source: "order", source_label: "Orders",
      target: "customer", target_label: "Customers",
      count: 780, coverage: 97.5, source_total: 800,
    },
    {
      relation: "customer_id", label: "Customer",
      source: "ticket", source_label: "Tickets",
      target: "customer", target_label: "Customers",
      count: 310, coverage: 51.7, source_total: 600,
    },
  ],
  hubs: [
    {
      id: "customer-1", label: "Northwind Partners", summary: "ENTERPRISE",
      entity: "customer", explorable: true, updated_at: null,
      resource_type: "customer", connections: 42,
      via: "Customer", via_label: "Orders · as customer",
    },
  ],
  totals: { records: 1850, entities: 4, relations: 2, links: 1090 },
};

/**
 * A small clustered network: two customer clusters joined by one shared
 * account manager. Small enough to assert on, structured enough that a
 * component which ignored the community field would visibly fail.
 */
export const recordNetwork = {
  focus: { key: "customer", label: "Customers" },
  available: [
    { key: "customer", label: "Customers" },
    { key: "project", label: "Projects" },
  ],
  nodes: [
    {
      key: "customer:c1", id: "c1", label: "Northwind Partners", summary: "ENTERPRISE",
      entity: "customer", entity_label: "Customers", explorable: true, status: "ACTIVE",
      anchor: true, community: "customer:c1", degree: 3, updated_at: null,
    },
    {
      key: "order:o1", id: "o1", label: "ORD-00001", summary: "",
      entity: "order", entity_label: "Orders", explorable: true, status: "PAID",
      anchor: false, community: "customer:c1", degree: 1, updated_at: null,
    },
    {
      key: "ticket:t1", id: "t1", label: "TIC-00001", summary: "Login fails",
      entity: "ticket", entity_label: "Tickets", explorable: true, status: "OPEN",
      anchor: false, community: "customer:c1", degree: 1, updated_at: null,
    },
    {
      key: "customer:c2", id: "c2", label: "Stonebridge Group", summary: "MID_MARKET",
      entity: "customer", entity_label: "Customers", explorable: true, status: "ACTIVE",
      anchor: true, community: "customer:c2", degree: 2, updated_at: null,
    },
    {
      key: "order:o2", id: "o2", label: "ORD-00002", summary: "",
      entity: "order", entity_label: "Orders", explorable: true, status: "PAID",
      anchor: false, community: "customer:c2", degree: 1, updated_at: null,
    },
    {
      key: "users:u1", id: "u1", label: "Ana Analyst", summary: "ana@nucleus.example",
      entity: "users", entity_label: "Users", explorable: false, status: "ACTIVE",
      anchor: false, community: "customer:c1", degree: 2, updated_at: null,
    },
  ],
  edges: [
    { source: "order:o1", target: "customer:c1", relation: "customer_id", label: "Customer", bridge: false },
    { source: "ticket:t1", target: "customer:c1", relation: "customer_id", label: "Customer", bridge: false },
    { source: "order:o2", target: "customer:c2", relation: "customer_id", label: "Customer", bridge: false },
    { source: "customer:c1", target: "users:u1", relation: "account_manager_id", label: "Account manager", bridge: false },
    { source: "customer:c2", target: "users:u1", relation: "account_manager_id", label: "Account manager", bridge: true },
  ],
  communities: [
    {
      id: "customer:c1", label: "Northwind Partners", entity: "customer", size: 4,
      mix: [
        { label: "Customers", count: 1 }, { label: "Orders", count: 1 },
        { label: "Tickets", count: 1 }, { label: "Users", count: 1 },
      ],
      members: [
        { key: "customer:c1", id: "c1", label: "Northwind Partners", entity: "customer", entity_label: "Customers", degree: 3, explorable: true },
        { key: "users:u1", id: "u1", label: "Ana Analyst", entity: "users", entity_label: "Users", degree: 2, explorable: false },
      ],
      internal_links: 3, external_links: 1,
    },
    {
      id: "customer:c2", label: "Stonebridge Group", entity: "customer", size: 2,
      mix: [{ label: "Customers", count: 1 }, { label: "Orders", count: 1 }],
      members: [
        { key: "customer:c2", id: "c2", label: "Stonebridge Group", entity: "customer", entity_label: "Customers", degree: 2, explorable: true },
      ],
      internal_links: 1, external_links: 1,
    },
  ],
  stats: { nodes: 6, edges: 5, communities: 2, modularity: 0.42, bridges: 1 },
};

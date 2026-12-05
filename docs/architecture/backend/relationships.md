# Relationships

How records connect (§44, §50).

The explorer answers questions about one dataset at a time. This answers the
question that follows the answer: *this ticket — who raised it, which customer,
which project, and what else is attached to that project?*

The connections are **derived from the schema, not declared here.** Every link
is a foreign key that already exists, so the map cannot fall behind the model:
adding a column with a `ForeignKey` makes the relationship appear, and removing
one makes it disappear. A hand-written adjacency list is a second description
of the database that is wrong the first time anybody migrates.

Two directions, because they answer different questions:

* **outbound** — what this record points at. One row each: a ticket has one
  customer.
* **inbound** — what points at this record. Many rows, so they are counted and
  sampled: a customer has three hundred orders, and the useful answer is "300,
  here are the newest ten".

## Expand and find path (the graph workbench's right-click menu)

Both name records by the network's node key, `<entity>:<id>` — the dataset key
for an explorer dataset, the table name for reference data (`users:…`).

- `GET /api/relationships/expand?key=&limit=40` (limit 1–200) returns the
  record and its one-hop neighbours, both directions: what it points at, then
  what points at it, newest first. `{nodes, edges, has_more, total}`, where
  `total` counts every neighbour and `has_more` says some were left out. Nodes
  and edges have `/network`'s shapes; a node's `community` is `""` (no
  partition is computed for a fragment), `anchor` is false, `degree` counts the
  returned edges, and every edge's `bridge` is false. Edges are derived from
  the returned set (`_edges_within`), so links among the neighbours are there
  too.
- `GET /api/relationships/path?from=&to=&max_depth=4` (depth 1–6) is a
  bidirectional breadth-first search over the foreign keys, both directions:
  each side expands a whole level at a time, one query per table, the smaller
  frontier first, stopping at the depth cap or 3,000 records. `{found, nodes,
  edges, depth}` ordered from → to; each edge keeps its real direction (the
  row holding the key is the `source`). Not found is
  `{found: false, nodes: [], edges: [], depth: 0}`.

Visibility is `/api/relationships/<type>/<id>`'s: `records.view`, no walking
through a dataset the reader may not read or a deleted row, and a starting
record the reader cannot see is the same 404 as one that does not exist.


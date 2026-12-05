# Seeded document collections for "Ask your documents" (§44)

Seeded document collections for "Ask your documents" (§44).

Rationale: docs/architecture/backend/modules/seed-knowledge.md

## Asking across collections

`POST /api/knowledge/ask` takes `collection_ids` — the whole scope, 1 to 20
collections, each one the reader can see (an unseen one is the same 404 as a
missing one). Retrieval ranks passages across all of them in one hybrid search
(`retrieval.search` already took a list). The question is stored on the
thread's collection — `collection_id`, or the first of the scope when only
`collection_ids` is sent — and the answer echoes `collection_ids` (the thread's
own first). Every citation carries the `collection_id` its passage came from.
Without `collection_ids` the behaviour is the single collection's, as before.

## Moving a document

`POST /api/knowledge/collections/<id>/documents/<doc>/move {to_collection_id}`
needs `knowledge.manage` and the right to change both collections. Nothing is
read again: the document's row and its passages (which carry their collection
for retrieval) are moved in one transaction, embeddings included. A target that
already holds the same file, or a file with the same checksum, is a 409 — two
copies would be cited twice for every answer they share. The move is audited on
the target collection, with the source in `before`.

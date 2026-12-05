# `src/components/knowledge` — Ask your documents

Document collections (§44): the ask panel with cited answers, the documents panel with uploads, citation highlighting in text and PDF, and the collection modal; `ask/` and `documents/` hold their parts.

## Files

| File | What it is |
| --- | --- |
| `AskPanel.tsx` | The conversation with one collection (§44): a question, an answer whose every claim carries a numbered citation, and the sources listed beneath it |
| `CollectionModal.tsx` | The colours a collection may wear — the design's series inks |
| `DocumentsPanel.tsx` | The files of one collection (§44): drop several at once, watch each one upload (cancel or retry it), then watch it being read — queued, reading, splitting, indexing, ready — or see why it failed and read it again |
| `MiniMarkdown.tsx` | The small Markdown a model writes — paragraphs, bullet and numbered lists, headings, **bold**, _italic_ and `code` — rendered as React elements (§43, §44) |
| `passage.tsx` | A text file's body with the cited passage marked (§44) |
| `PdfPageHighlight.tsx` | One page of a PDF, drawn with pdf.js, with the cited passage marked (§44) |

## Folders

- [`src/components/knowledge/ask`](ask/docs.md) — Asking a collection
- [`src/components/knowledge/documents`](documents/docs.md) — A collection's documents

## Tests

`knowledge.test.tsx`.

## Entry points and exports

- `AskPanel.tsx` — `AskPanel`
- `CollectionModal.tsx` — `CollectionModal`
- `DocumentsPanel.tsx` — `DocumentsPanel`
- `MiniMarkdown.tsx` — `MiniMarkdown`, `toBlocks`, `inline`
- `passage.tsx` — `findPassage`, `MarkedText`
- `PdfPageHighlight.tsx` — `PdfPageHighlight`

## Neighbours

Uses: [`src/api`](../../api/docs.md), [`src/components`](../docs.md), [`src/components/icons`](../icons/docs.md), [`src/framework`](../../framework/docs.md), [`src/lib`](../../lib/docs.md), [`src/styles`](../../styles/docs.md).

Used by: [`src/components/files`](../files/docs.md), [`src/components/insights`](../insights/docs.md), [`src/pages/DocumentsPage`](../../pages/DocumentsPage/docs.md), [`src/pages/DocumentsPage/parts`](../../pages/DocumentsPage/parts/docs.md).

Part of [`src/components`](../docs.md).

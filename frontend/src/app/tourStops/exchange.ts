/** Tours of the pages that move data in and out: files, the import wizard and exports. */

import type { TourStop } from "@/app/tours";

export const exchangeTours: Record<string, TourStop[]> = {
  "/files": [
    {
      title: "Folders, and what is actually in them",
      description:
        "Storage is object storage underneath, so a folder here is a prefix rather than a directory. That is why moving a large folder is instant and why a file can be linked to without being downloaded.",
    },
    {
      target: "folder-tree",
      title: "The tree is the permission boundary",
      description:
        "A folder you may not read is not in the tree at all — not greyed, not empty. Showing the name of a folder somebody cannot open tells them something about the organisation they were not meant to learn.",
    },
    {
      target: "dropzone",
      title: "Uploads are resumable and counted",
      description:
        "Each file goes straight to storage rather than through the application, so a large one does not hold a request open. The tray keeps its own state — closing this page does not cancel what is already in flight.",
    },
    {
      target: "file-list",
      title: "Previewed rather than downloaded",
      description:
        "Images, PDFs and text open in place. A file you must download to identify is a file you download three times, and every one of those copies then lives on somebody's laptop.",
    },
    {
      target: "file-list",
      title: "Tick rows to act on several",
      description:
        "Move, download or delete a selection in one gesture — one confirmation for a dozen files rather than a dozen. Dragging a ticked row onto a folder in the rail moves the whole selection, because “these nine belong in Contracts” is one decision.",
    },
    {
      target: "file-total",
      title: "The size is the folder's, not the page's",
      description:
        "Counted on the server over everything beneath it, so it does not change as you scroll. A total that grew while you paged would be a total nobody could quote.",
    },
  ],

  "/exports": [
    {
      title: "Taking rows out of the platform",
      description:
        "An export is a job, not a download: it is queued, it runs on the server, and the file waits for you. That is what makes a four-hundred-thousand-row export possible at all.",
    },
    {
      target: "new-export",
      title: "The estimate comes before the queue",
      description:
        "How many rows, how big, and how long — asked of the server before anything is started. An export whose size you only learn when it finishes is one somebody cancels and re-runs three times.",
    },
    {
      target: "exports-table",
      title: "Every export is somebody carrying data out",
      description:
        "Which is why each one is attributed, retained for a stated period and then removed. A file that lives forever on a shared link is the part of an export that outlasts the reason for it.",
    },
    {
      target: "limits",
      title: "The ceiling is the platform's, not the page's",
      description:
        "Row and size limits come from the server and are shown before you commit. A refusal after a five-minute wait is a refusal that cost five minutes.",
    },
  ],

  "/import": [
    {
      title: "A guided import, in four steps",
      description:
        "Choose a file, say what its columns mean, look at what will happen, then do it. Nothing is written until the last of those, which is what makes the third step worth reading.",
    },
    {
      target: "import-file",
      title: "The dialect is detected and shown",
      description:
        "Separator, quoting and encoding are guessed from the file and then stated, so you can correct the guess. A silent guess is how a semicolon-separated file becomes one column of nonsense.",
    },
    {
      target: "import-mapping",
      title: "Columns are mapped to declared fields",
      description:
        "The targets come from the dataset's own declaration, so an import cannot write to a field the platform does not have. Required fields left unmapped are named rather than discovered on the run.",
    },
    {
      target: "import-preview",
      title: "Rehearsed against the real validators",
      description:
        "The preview runs the same checks the write will, so a row that will be rejected is rejected here, with its reason and its line number. It is the difference between an import you can fix and one you have to undo.",
    },
    {
      target: "import-history",
      title: "Every run is kept, with its problems",
      description:
        "Including the rejected rows as a file you can download, correct and feed back in. An import that reports “412 failed” and cannot say which is an import somebody redoes from the top.",
    },
  ],
};

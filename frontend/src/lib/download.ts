/**
 * Hand a signed download URL to the browser.
 *
 * An anchor rather than `window.open`: the URL carries
 * `Content-Disposition: attachment`, so the browser downloads and stays on
 * this page; a `window.open` issued after an awaited request is no longer a
 * user gesture, so popup blockers stop it; and an opened tab without
 * `noopener` hands a stored (possibly user-uploaded HTML) file `window.opener`.
 */
export function startDownload(url: string): void {
  const link = document.createElement("a");
  link.href = url;
  link.rel = "noopener noreferrer";
  document.body.append(link);
  link.click();
  link.remove();
}

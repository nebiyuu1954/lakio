/**
 * Customer HTML in a fully locked frame (security-guidelines.md, "No unsafe HTML"):
 * an empty `sandbox` turns off scripts, forms, pop-ups and same-origin access, and the
 * content security policy stops anything but images, inline styles and fonts loading.
 * Stricter than Plunk's preview, which allows same-origin access to measure height.
 */
const POLICY =
  "default-src 'none'; img-src https: data:; style-src 'unsafe-inline'; font-src https: data:";

export function previewDocument(html: string): string {
  return `<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="${POLICY}"><base target="_blank"></head><body>${html}</body></html>`;
}

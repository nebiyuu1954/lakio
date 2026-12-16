import { previewDocument } from '../preview';

export function EmailPreviewFrame({ html }: { html: string }) {
  return (
    <iframe
      title="Email preview"
      sandbox=""
      referrerPolicy="no-referrer"
      srcDoc={previewDocument(html)}
      className="h-[420px] w-full rounded-md border bg-white"
    />
  );
}

import { useState } from 'react';

import { CopyButton } from '@/core/components/CopyButton';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/core/ui/tabs';

export interface CodeVariant {
  /** Tab label, such as "cURL" or "Python". Also the remembered choice. */
  language: string;
  code: string;
}

interface CodeSampleProps {
  variants: readonly CodeVariant[];
  /** Read by screen readers, for example "Send an email". */
  label: string;
}

const STORAGE_KEY = 'lakio.site.codeLanguage';

function readRemembered(variants: readonly CodeVariant[]) {
  try {
    const saved = window.sessionStorage.getItem(STORAGE_KEY);
    if (saved && variants.some((variant) => variant.language === saved)) return saved;
  } catch {
    // Storage can be blocked; fall back to the first tab.
  }
  return variants[0]?.language ?? '';
}

/**
 * Code in language tabs with a copy button. The chosen language is remembered for
 * the visit, so every sample on the site opens in the visitor's language.
 */
export function CodeSample({ variants, label }: CodeSampleProps) {
  const [language, setLanguage] = useState(() => readRemembered(variants));

  function choose(next: string) {
    setLanguage(next);
    try {
      window.sessionStorage.setItem(STORAGE_KEY, next);
    } catch {
      // Remembering is a nicety, not a requirement.
    }
  }

  const active = variants.find((variant) => variant.language === language) ?? variants[0];

  return (
    <Tabs value={language} onValueChange={choose} className="overflow-hidden rounded-lg bg-code">
      <div className="flex items-center justify-between gap-2 border-b border-code-foreground/10 px-2 py-2 sm:px-3">
        <TabsList aria-label={label} className="h-9 min-w-0 overflow-x-auto bg-transparent p-0">
          {variants.map((variant) => (
            <TabsTrigger
              key={variant.language}
              value={variant.language}
              className="px-2 text-code-foreground/70 hover:text-code-foreground sm:px-3 data-[state=active]:bg-code-foreground/10 data-[state=active]:text-code-foreground"
            >
              {variant.language}
            </TabsTrigger>
          ))}
        </TabsList>
        {active ? <CopyButton value={active.code} label="Copy" /> : null}
      </div>
      {variants.map((variant) => (
        <TabsContent key={variant.language} value={variant.language} className="mt-0">
          <pre className="overflow-x-auto p-5 font-mono text-sm leading-6 text-code-foreground">
            <code>{variant.code}</code>
          </pre>
        </TabsContent>
      ))}
    </Tabs>
  );
}

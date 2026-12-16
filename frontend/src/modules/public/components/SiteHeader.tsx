import * as DialogPrimitive from '@radix-ui/react-dialog';
import { Link } from '@tanstack/react-router';
import { ChevronDown, Menu, X } from 'lucide-react';
import { useState } from 'react';

import { Button } from '@/core/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/core/ui/dropdown-menu';
import { findLivePage, productMenu, resourcesMenu, type SitePage } from '../content/pages';
import { SiteLink } from './SiteLink';
import { SiteLogo } from './SiteLogo';

const navLinkClass =
  'rounded-md px-3 py-2 text-sm font-medium text-foreground transition-colors hover:bg-accent';

function MenuEntry({ page }: { page: SitePage }) {
  return (
    <DropdownMenuItem asChild className="items-start">
      <SiteLink path={page.path} className="flex flex-col items-start gap-0.5">
        <span className="font-medium">{page.label}</span>
        {page.description ? (
          <span className="text-xs text-muted-foreground">{page.description}</span>
        ) : null}
      </SiteLink>
    </DropdownMenuItem>
  );
}

function ProductDropdown() {
  const groups = productMenu();
  const changelog = findLivePage('changelog');
  if (groups.length === 0) return null;
  return (
    <DropdownMenu>
      <DropdownMenuTrigger className={`${navLinkClass} inline-flex items-center gap-1`}>
        Product
        <ChevronDown className="h-4 w-4" aria-hidden="true" />
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="w-80 p-2">
        {groups.map(({ group, items }) => (
          <div key={group}>
            <DropdownMenuLabel className="text-xs text-muted-foreground">{group}</DropdownMenuLabel>
            {items.map((page) => (
              <MenuEntry key={page.id} page={page} />
            ))}
          </div>
        ))}
        {changelog ? (
          <>
            <DropdownMenuSeparator />
            <MenuEntry page={{ ...changelog, label: 'What shipped recently' }} />
          </>
        ) : null}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

function ResourcesDropdown() {
  const items = resourcesMenu();
  if (items.length === 0) return null;
  return (
    <DropdownMenu>
      <DropdownMenuTrigger className={`${navLinkClass} inline-flex items-center gap-1`}>
        Resources
        <ChevronDown className="h-4 w-4" aria-hidden="true" />
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="w-72 p-2">
        {items.map((page) => (
          <MenuEntry key={page.id} page={page} />
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

function TopLink({ id }: { id: string }) {
  const page = findLivePage(id);
  if (!page) return null;
  return (
    <SiteLink path={page.path} className={navLinkClass}>
      {page.label}
    </SiteLink>
  );
}

function MobileMenu() {
  const [open, setOpen] = useState(false);
  const close = () => setOpen(false);
  const sections = [
    ...productMenu().map(({ group, items }) => ({ title: group, items })),
    {
      title: 'More',
      items: [
        findLivePage('pricing'),
        findLivePage('docs'),
        ...resourcesMenu(),
        findLivePage('why-lakio'),
      ].filter((page): page is SitePage => Boolean(page)),
    },
  ].filter((section) => section.items.length > 0);

  return (
    <DialogPrimitive.Root open={open} onOpenChange={setOpen}>
      <DialogPrimitive.Trigger asChild>
        <Button variant="ghost" size="icon" aria-label="Open menu" className="lg:hidden">
          <Menu className="h-5 w-5" />
        </Button>
      </DialogPrimitive.Trigger>
      <DialogPrimitive.Portal>
        <DialogPrimitive.Content className="fixed inset-0 z-50 flex flex-col overflow-y-auto bg-background data-[state=open]:animate-in data-[state=open]:fade-in-0 data-[state=closed]:animate-out data-[state=closed]:fade-out-0">
          <DialogPrimitive.Title className="sr-only">Menu</DialogPrimitive.Title>
          <DialogPrimitive.Description className="sr-only">
            Every page of the Lakio website
          </DialogPrimitive.Description>
          <div className="flex h-16 items-center justify-between border-b px-6">
            <SiteLogo />
            <DialogPrimitive.Close asChild>
              <Button variant="ghost" size="icon" aria-label="Close menu">
                <X className="h-5 w-5" />
              </Button>
            </DialogPrimitive.Close>
          </div>
          <nav aria-label="Mobile" className="flex flex-1 flex-col gap-8 px-6 py-8">
            {sections.map((section) => (
              <div key={section.title} className="space-y-2">
                <p className="text-xs font-medium text-muted-foreground">{section.title}</p>
                <ul className="space-y-1">
                  {section.items.map((page) => (
                    <li key={page.id}>
                      <SiteLink
                        path={page.path}
                        onClick={close}
                        className="block py-2 text-base font-medium"
                      >
                        {page.label}
                      </SiteLink>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
            <div className="mt-auto flex flex-col gap-3">
              <Button asChild variant="outline" size="lg">
                <Link to="/login" onClick={close}>
                  Log in
                </Link>
              </Button>
              <Button asChild size="lg">
                <Link to="/register" onClick={close}>
                  Start free in sandbox
                </Link>
              </Button>
            </div>
          </nav>
        </DialogPrimitive.Content>
      </DialogPrimitive.Portal>
    </DialogPrimitive.Root>
  );
}

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b bg-background">
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-6 px-6 sm:px-10">
        <SiteLogo />
        <nav aria-label="Main" className="hidden items-center gap-1 lg:flex">
          <ProductDropdown />
          <TopLink id="pricing" />
          <TopLink id="docs" />
          <ResourcesDropdown />
          <TopLink id="why-lakio" />
        </nav>
        <div className="ml-auto flex items-center gap-2">
          <Button asChild variant="ghost" className="hidden lg:inline-flex">
            <Link to="/login">Log in</Link>
          </Button>
          <Button asChild className="px-3 sm:px-4">
            <Link to="/register">Start free in sandbox</Link>
          </Button>
          <MobileMenu />
        </div>
      </div>
    </header>
  );
}

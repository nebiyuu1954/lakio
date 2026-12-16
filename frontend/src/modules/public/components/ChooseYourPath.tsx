import { Link } from '@tanstack/react-router';
import { Code2, Users } from 'lucide-react';

import { Button } from '@/core/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/core/ui/tabs';
import { sendEmailSamples } from '../content/api';
import { capabilitiesFor } from '../content/platform';
import { CapabilityCard } from './CapabilityCard';
import { CodeSample } from './CodeSample';

/**
 * The homepage's split: developers see code first; business teams see what they
 * can do without it. Both tabs read the same capability list.
 */
export function ChooseYourPath() {
  return (
    <Tabs defaultValue="developers" className="space-y-8">
      <TabsList aria-label="Choose your path" className="h-auto gap-1">
        <TabsTrigger value="developers" className="gap-2 px-3 py-2 text-sm sm:px-4">
          <Code2 aria-hidden="true" className="h-4 w-4" />
          For developers
        </TabsTrigger>
        <TabsTrigger value="teams" className="gap-2 px-3 py-2 text-sm sm:px-4">
          <Users aria-hidden="true" className="h-4 w-4" />
          For business teams
        </TabsTrigger>
      </TabsList>

      <TabsContent value="developers" className="mt-0">
        <div className="grid gap-8 lg:grid-cols-5">
          <div className="min-w-0 space-y-4 lg:col-span-3">
            <h3 className="text-xl font-semibold">
              One API call from the language you already use
            </h3>
            <CodeSample label="Send an email" variants={sendEmailSamples} />
            <p className="text-sm text-muted-foreground">
              Lakio answers at once with the email’s id and delivers it in the background.
            </p>
          </div>
          <ul className="grid content-start gap-4 lg:col-span-2">
            {capabilitiesFor('developers')
              .filter((capability) =>
                ['sandbox', 'webhooks', 'sdks', 'ai-tools'].includes(capability.id),
              )
              .map((capability) => (
                <CapabilityCard key={capability.id} capability={capability} />
              ))}
          </ul>
        </div>
      </TabsContent>

      <TabsContent value="teams" className="mt-0 space-y-6">
        <div className="max-w-2xl space-y-2">
          <h3 className="text-xl font-semibold">Email for your whole business, no code needed</h3>
          <p className="text-base leading-7 text-muted-foreground">
            Connect the tools you already use, design emails your team can edit, and reach your
            customers with newsletters and automatic journeys.
          </p>
        </div>
        <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {capabilitiesFor('teams')
            .filter(
              (capability) => capability.group !== 'Deliver' && capability.group !== 'Observe',
            )
            .map((capability) => (
              <CapabilityCard key={capability.id} capability={capability} />
            ))}
        </ul>
        <p className="text-base leading-7">
          Today, a developer connects your website or app in an afternoon.{' '}
          <Button asChild variant="link" className="h-auto p-0 text-base">
            <Link to="/register">Start free in sandbox</Link>
          </Button>
        </p>
      </TabsContent>
    </Tabs>
  );
}

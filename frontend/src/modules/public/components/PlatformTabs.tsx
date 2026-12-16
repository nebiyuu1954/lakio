import type { ComponentType } from 'react';

import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/core/ui/tabs';
import { capabilitiesIn, platformGroups, type PlatformGroup } from '../content/platform';
import { CapabilityCard } from './CapabilityCard';
import { MessageJourney } from './MessageJourney';
import { WorkflowDrawing } from './WorkflowDrawing';

/** Drawings shown beside a group's capabilities, where one helps. */
const drawings: Partial<Record<PlatformGroup, ComponentType>> = {
  Automate: WorkflowDrawing,
  Observe: MessageJourney,
};

/** The whole platform in five tabs: Send, Engage, Automate, Deliver, Observe. */
export function PlatformTabs() {
  return (
    <Tabs defaultValue="Send" className="space-y-8">
      <TabsList aria-label="Lakio platform" className="h-auto flex-wrap justify-start gap-1">
        {platformGroups.map(({ group }) => (
          <TabsTrigger key={group} value={group} className="px-4 py-2 text-sm">
            {group}
          </TabsTrigger>
        ))}
      </TabsList>
      {platformGroups.map(({ group, summary }) => {
        const Drawing = drawings[group];
        return (
          <TabsContent key={group} value={group} className="mt-0 space-y-6">
            <h3 className="text-xl font-semibold">{summary}</h3>
            <div className={Drawing ? 'grid gap-6 lg:grid-cols-5' : undefined}>
              <ul
                className={
                  Drawing
                    ? 'grid content-start gap-4 sm:grid-cols-2 lg:col-span-3'
                    : 'grid gap-4 sm:grid-cols-2 lg:grid-cols-4'
                }
              >
                {capabilitiesIn(group).map((capability) => (
                  <CapabilityCard key={capability.id} capability={capability} />
                ))}
              </ul>
              {Drawing ? (
                <div className="min-w-0 lg:col-span-2">
                  <Drawing />
                </div>
              ) : null}
            </div>
          </TabsContent>
        );
      })}
    </Tabs>
  );
}

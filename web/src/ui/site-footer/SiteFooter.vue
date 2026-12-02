<script setup lang="ts">
import type { HTMLAttributes } from "vue";
import { cn } from "@/lib/utils";
import { Container } from "@/ui/container";
import type { SiteFooterColumn } from ".";
import { useFuseLocale } from "@/lib/locale";

interface Props {
  description?: string;
  columns?: SiteFooterColumn[];
  copyright?: string;
  navigationLabel?: string;
  class?: HTMLAttributes["class"];
}

const props = withDefaults(defineProps<Props>(), {
  columns: () => [],
  navigationLabel: () => useFuseLocale().siteFooter.navigationLabel,
});
</script>

<template>
  <footer :class="cn('bg-background py-12 md:py-16', props.class)">
    <Container class="flex flex-col gap-12">
      <div
        class="grid gap-12 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] lg:gap-16"
      >
        <div class="flex max-w-sm flex-col gap-6">
          <div v-if="$slots.logo" class="flex">
            <slot name="logo" />
          </div>
          <p v-if="description" class="text-body-md text-muted-foreground">
            {{ description }}
          </p>
          <slot name="newsletter" />
        </div>
        <nav
          v-if="columns.length"
          :aria-label="navigationLabel"
          class="grid grid-cols-2 gap-8 sm:grid-cols-3"
        >
          <div
            v-for="column in columns"
            :key="column.title"
            class="flex flex-col gap-4"
          >
            <h3 class="text-body-sm font-semibold text-foreground">
              {{ column.title }}
            </h3>
            <ul class="flex flex-col gap-3">
              <li v-for="link in column.links" :key="link.label">
                <a
                  :href="link.href"
                  class="rounded-sm text-body-sm text-muted-foreground transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring/50 focus-visible:outline-none"
                >
                  {{ link.label }}
                </a>
              </li>
            </ul>
          </div>
        </nav>
      </div>
      <div
        v-if="copyright || $slots.social"
        class="flex flex-col-reverse gap-6 border-t border-border pt-8 sm:flex-row sm:items-center sm:justify-between"
      >
        <p v-if="copyright" class="text-body-sm text-muted-foreground">
          {{ copyright }}
        </p>
        <div
          v-if="$slots.social"
          class="flex items-center gap-4 text-muted-foreground [&_a]:transition-colors [&_a:hover]:text-foreground [&_svg]:size-5"
        >
          <slot name="social" />
        </div>
      </div>
    </Container>
  </footer>
</template>

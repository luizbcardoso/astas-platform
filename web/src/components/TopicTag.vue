<script setup lang="ts">
import { RouterLink } from "vue-router";
import type { Area, Localized } from "@/api";
import { AREA_VAR } from "@/areas";
import { useDashboard } from "@/composables/useDashboard";

/** A topic is always written with its code; the area colour is only a second cue (palette.yaml). */
const props = defineProps<{ code: string; label?: Localized; area?: Area | null; plain?: boolean; hideCode?: boolean }>();
const { to, text } = useDashboard();
</script>

<template>
  <component
    :is="props.plain ? 'span' : RouterLink"
    :to="props.plain ? undefined : to('topic', { code })"
    class="inline-flex max-w-full items-center gap-2 rounded-sm text-body-sm focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
    :class="props.plain ? '' : 'min-h-11 underline-offset-4 hover:underline'"
  >
    <span v-if="area" aria-hidden="true" class="size-2.5 shrink-0 rounded-full" :style="{ backgroundColor: AREA_VAR[area] }" />
    <span v-if="!hideCode" class="font-semibold tabular-nums">{{ code }}</span>
    <span v-if="label" class="min-w-0" :lang="text(label).lang">{{ text(label).text }}</span>
  </component>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import type { Program } from "@/api";
import { localized, type Language } from "@/i18n";

/**
 * Program name centred in the top bar, only where it fits on one line (D91): an empty first item holds the
 * visible line, and a name too wide for it wraps to a second line that the fixed height clips away.
 */
const props = defineProps<{ program?: Program }>();
const { locale } = useI18n();
const name = computed(() => {
  const value = localized(props.program?.name, locale.value as Language);
  return { ...value, text: value.text.replace(/^Programa de /, "") };
});
</script>

<template>
  <p
    v-if="program"
    class="flex h-[1lh] min-w-0 flex-1 flex-wrap justify-center overflow-hidden text-action-md font-medium text-muted-foreground"
  >
    <span aria-hidden="true" class="h-[1lh] w-0" />
    <span class="whitespace-nowrap" :lang="name.lang">{{ name.text }}</span>
  </p>
</template>

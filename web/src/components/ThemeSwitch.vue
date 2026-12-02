<script setup lang="ts">
import { Moon, Sun } from "@lucide/vue";
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { useColorMode } from "@/composables/useColorMode";
import { ToggleGroup, ToggleGroupItem } from "@/ui/toggle";

/** Light and dark as a segmented switch next to the logo, as on the FUSE site (D96). */
const { t } = useI18n();
const { isDark, setTheme } = useColorMode();
const theme = computed({
  get: () => (isDark.value ? "dark" : "light"),
  set: (value: unknown) => {
    if (value === "light" || value === "dark") setTheme(value);
  },
});
</script>

<template>
  <ToggleGroup v-model="theme" type="single" variant="segmented" size="sm" :aria-label="t('settings.theme')">
    <ToggleGroupItem value="light" :aria-label="t('settings.light')" class="min-h-9 min-w-9 px-2"><Sun aria-hidden="true" /></ToggleGroupItem>
    <ToggleGroupItem value="dark" :aria-label="t('settings.dark')" class="min-h-9 min-w-9 px-2"><Moon aria-hidden="true" /></ToggleGroupItem>
  </ToggleGroup>
</template>

<script setup lang="ts">
import { Moon, Sun } from "@lucide/vue";
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute, useRouter } from "vue-router";
import { useColorMode } from "@/composables/useColorMode";
import { isLanguage, setLanguage } from "@/i18n";
import { ToggleGroup, ToggleGroupItem } from "@/ui/toggle";

/** Language and theme as two segmented switches (D91); `stacked` gives them 44 px targets for the phone sheet. */
const props = defineProps<{ stacked?: boolean }>();

const { t, locale } = useI18n();
const route = useRoute();
const router = useRouter();
const { isDark, setTheme } = useColorMode();

const item = computed(() => (props.stacked ? "min-h-11 min-w-11" : ""));

const language = computed({
  get: () => locale.value,
  set: (value: unknown) => {
    if (typeof value !== "string" || !isLanguage(value) || value === locale.value) return;
    setLanguage(value);
    router.replace({ query: { ...route.query, lang: value } });
  },
});

const theme = computed({
  get: () => (isDark.value ? "dark" : "light"),
  set: (value: unknown) => {
    if (value === "light" || value === "dark") setTheme(value);
  },
});
</script>

<template>
  <div :class="stacked ? 'flex flex-wrap items-center gap-3' : 'flex items-center gap-2'" role="group" :aria-label="t('a11y.settings')">
    <ToggleGroup v-model="language" type="single" variant="segmented" size="sm" :aria-label="t('settings.language')">
      <ToggleGroupItem value="pt-BR" lang="pt-BR" :aria-label="`PT, ${t('settings.pt')}`" :class="item">PT</ToggleGroupItem>
      <ToggleGroupItem value="en" lang="en" :aria-label="`EN, ${t('settings.en')}`" :class="item">EN</ToggleGroupItem>
    </ToggleGroup>
    <ToggleGroup v-model="theme" type="single" variant="segmented" size="sm" :aria-label="t('settings.theme')">
      <ToggleGroupItem value="light" :aria-label="t('settings.light')" :class="item"><Sun aria-hidden="true" /></ToggleGroupItem>
      <ToggleGroupItem value="dark" :aria-label="t('settings.dark')" :class="item"><Moon aria-hidden="true" /></ToggleGroupItem>
    </ToggleGroup>
  </div>
</template>

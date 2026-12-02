<script setup lang="ts">
import { Languages, Moon, Sun } from "@lucide/vue";
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute, useRouter } from "vue-router";
import { useColorMode } from "@/composables/useColorMode";
import { isLanguage, setLanguage } from "@/i18n";
import { Button } from "@/ui/button";

defineProps<{ stacked?: boolean }>();

const { t } = useI18n();
const route = useRoute();
const router = useRouter();
const { isDark, toggle } = useColorMode();

const other = computed(() => t("settings.switchLanguageLang"));

function switchLanguage() {
  const language = other.value;
  if (!isLanguage(language)) return;
  setLanguage(language);
  router.replace({ query: { ...route.query, lang: language } });
}
</script>

<template>
  <div :class="stacked ? 'flex flex-col gap-2' : 'flex items-center gap-1'" role="group" :aria-label="t('a11y.settings')">
    <Button
      variant="ghost"
      size="md"
      :class="stacked ? 'min-h-11 justify-start' : 'min-h-11 min-w-11'"
      :lang="other"
      :icon-leading="Languages"
      @click="switchLanguage"
    >
      {{ t("settings.switchLanguage") }}
    </Button>
    <Button
      variant="ghost"
      size="md"
      :class="stacked ? 'min-h-11 justify-start' : 'min-h-11 min-w-11'"
      :icon-leading="isDark ? Sun : Moon"
      @click="toggle"
    >
      {{ isDark ? t("settings.toLight") : t("settings.toDark") }}
    </Button>
  </div>
</template>

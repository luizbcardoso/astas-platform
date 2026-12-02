<script setup lang="ts">
import { useI18n } from "vue-i18n";

const { t } = useI18n();
</script>

<template>
  <a
    href="#conteudo"
    class="sr-only z-[60] rounded-md bg-primary px-4 py-3 text-action-md text-primary-foreground focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
  >
    {{ t("a11y.skip") }}
  </a>
  <RouterView />
</template>

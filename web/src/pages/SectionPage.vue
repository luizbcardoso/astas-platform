<script setup lang="ts">
import { useI18n } from "vue-i18n";
import { useRoute } from "vue-router";

const { t } = useI18n();
const route = useRoute();
</script>

<template>
  <article class="flex animate-fade flex-col gap-4">
    <h1 tabindex="-1" class="text-heading-3 font-semibold tablet:text-heading-2">{{ t(String(route.meta.title)) }}</h1>
    <p class="max-w-prose text-body-lg text-muted-foreground">{{ t("pages.soon") }}</p>
  </article>
</template>

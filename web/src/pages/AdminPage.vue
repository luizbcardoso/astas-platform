<script setup lang="ts">
import { useI18n } from "vue-i18n";
import { usePageTitle } from "@/composables/usePageTitle";

const { t } = useI18n();
usePageTitle();
</script>

<template>
  <main id="conteudo" tabindex="-1" class="mx-auto flex min-h-svh max-w-3xl flex-col gap-4 bg-background px-4 py-8 text-foreground">
    <h1 tabindex="-1" class="text-heading-3 font-semibold">{{ t("admin.title") }}</h1>
    <p class="text-body-lg text-muted-foreground">{{ t("admin.soon") }}</p>
  </main>
</template>

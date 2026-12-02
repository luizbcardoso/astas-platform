<script setup lang="ts">
import { computed, inject } from "vue";
import { useI18n } from "vue-i18n";
import { localized, type Language } from "@/i18n";
import { PROGRAM } from "@/program";

const { t, locale } = useI18n();
const program = inject(PROGRAM);
const name = computed(() => localized(program?.value?.name, locale.value as Language));
</script>

<template>
  <article class="flex flex-col gap-6">
    <header class="flex max-w-prose flex-col gap-2">
      <h1
        tabindex="-1"
        class="animate-slide-up text-heading-4 font-semibold text-balance motion-duration-300 tablet:text-heading-2"
        :lang="name.lang"
      >
        {{ name.text }}
      </h1>
      <p class="animate-slide-up text-body-lg text-muted-foreground motion-duration-300 motion-delay-75">
        {{ t("pages.soon") }}
      </p>
    </header>
  </article>
</template>

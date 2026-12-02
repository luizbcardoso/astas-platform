<script setup lang="ts">
import { computed, inject } from "vue";
import { useI18n } from "vue-i18n";
import BrandLogo from "@/components/BrandLogo.vue";
import { localized, type Language } from "@/i18n";
import { PROGRAM } from "@/program";

const { t, locale } = useI18n();
const program = inject(PROGRAM);
const name = computed(() => localized(program?.value?.name, locale.value as Language));
</script>

<template>
  <article class="flex animate-fade flex-col gap-6">
    <div class="flex flex-wrap items-center gap-6">
      <BrandLogo
        v-if="program?.logo?.on_light && program.logo.on_dark"
        :light="`/${program.logo.on_light}`"
        :dark="`/${program.logo.on_dark}`"
        alt=""
        :height="48"
      />
      <BrandLogo light="/brand/ufn-on-light.svg" dark="/brand/ufn-on-dark.svg" :alt="t('brand.ufn')" :height="48" />
    </div>
    <h1 tabindex="-1" class="text-heading-3 font-semibold tablet:text-heading-2" :lang="name.lang">{{ name.text }}</h1>
    <p class="max-w-prose text-body-lg text-muted-foreground">{{ t("pages.soon") }}</p>
  </article>
</template>

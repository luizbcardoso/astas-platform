<script setup lang="ts">
import { computed, inject } from "vue";
import { useI18n } from "vue-i18n";
import BrandLogo from "@/components/BrandLogo.vue";
import { localized, type Language } from "@/i18n";
import { PROGRAM } from "@/program";

const { t, locale } = useI18n();
const program = inject(PROGRAM);
const name = computed(() => localized(program?.value?.name, locale.value as Language));
const mark = computed(() => program?.value?.logo);
</script>

<template>
  <article class="@container flex flex-col gap-6">
    <!-- Name on the left, program mark on the right of the same row; the mark only shows when the row has room (D90). -->
    <div class="flex items-center justify-between gap-6">
      <header class="flex min-w-0 max-w-prose flex-col gap-2">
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
      <BrandLogo
        v-if="mark?.vertical_on_light && mark.vertical_on_dark"
        :light="`/${mark.vertical_on_light}`"
        :dark="`/${mark.vertical_on_dark}`"
        alt=""
        class="hidden h-28 w-auto shrink-0 animate-focus opacity-70 motion-duration-300 motion-delay-150 @2xl:block"
      />
    </div>
  </article>
</template>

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
  <article class="relative isolate flex flex-col gap-6">
    <!-- Program mark as a quiet watermark (D87): grey, low opacity, behind the text, scrolls with the page. -->
    <div
      v-if="mark?.vertical_on_light && mark.vertical_on_dark"
      aria-hidden="true"
      class="pointer-events-none absolute top-0 right-0 -z-10 opacity-[.12] grayscale select-none dark:opacity-10"
    >
      <BrandLogo
        :light="`/${mark.vertical_on_light}`"
        :dark="`/${mark.vertical_on_dark}`"
        alt=""
        class="h-[clamp(8rem,22vw,15rem)] w-auto animate-focus motion-duration-300 motion-delay-150"
      />
    </div>
    <div class="flex min-h-[clamp(8rem,22vw,15rem)] max-w-prose flex-col gap-4 pt-2">
      <h1
        tabindex="-1"
        class="animate-slide-up text-heading-3 font-semibold motion-duration-300 tablet:text-heading-2"
        :lang="name.lang"
      >
        {{ name.text }}
      </h1>
      <p class="animate-slide-up text-body-lg text-muted-foreground motion-duration-300 motion-delay-75">
        {{ t("pages.soon") }}
      </p>
    </div>
  </article>
</template>
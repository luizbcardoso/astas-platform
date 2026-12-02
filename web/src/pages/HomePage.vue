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
  <article class="flex flex-col gap-6">
    <!-- Program mark at the left of the name, in its own colours; near the text colour in dark (D88). -->
    <div class="flex items-center gap-4 tablet:gap-6">
      <BrandLogo
        v-if="mark?.vertical_on_light && mark.vertical_on_dark"
        :light="`/${mark.vertical_on_light}`"
        :dark="`/${mark.vertical_on_dark}`"
        alt=""
        class="h-[clamp(4rem,14vw,7rem)] w-auto shrink-0 animate-focus motion-duration-300 dark:opacity-90"
      />
      <div class="flex min-w-0 max-w-prose flex-col gap-2">
        <h1
          tabindex="-1"
          class="animate-slide-up text-heading-4 font-semibold motion-duration-300 tablet:text-heading-2"
          :lang="name.lang"
        >
          {{ name.text }}
        </h1>
        <p class="animate-slide-up text-body-lg text-muted-foreground motion-duration-300 motion-delay-75">
          {{ t("pages.soon") }}
        </p>
      </div>
    </div>
  </article>
</template>

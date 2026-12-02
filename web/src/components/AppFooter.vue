<script setup lang="ts">
import { useI18n } from "vue-i18n";
import BrandLogo from "@/components/BrandLogo.vue";
import type { Program } from "@/api";
import { localized, type Language } from "@/i18n";
import { Container } from "@/ui/container";

/** One quiet row (D86): credit with the Overclock logo on one side, program and UFN logos on the other, all grey. */
defineProps<{ program?: Program }>();
const { t, locale } = useI18n();
</script>

<template>
  <footer class="border-t border-border bg-background py-6">
    <Container class="flex flex-wrap items-center justify-between gap-x-8 gap-y-4">
      <p class="flex items-center gap-2 text-body-sm text-muted-foreground">
        <span>{{ t("footer.credit") }}</span>
        <BrandLogo
          class="logo-quiet"
          light="/brand/overclock-horizontal-on-light.svg"
          dark="/brand/overclock-horizontal-on-dark.svg"
          :alt="t('brand.overclock')"
          :height="16"
        />
      </p>
      <div class="flex flex-wrap items-center gap-5">
        <BrandLogo
          v-if="program?.logo?.on_light && program.logo.on_dark"
          class="logo-quiet"
          :light="`/${program.logo.on_light}`"
          :dark="`/${program.logo.on_dark}`"
          :alt="localized(program.name, locale as Language).text"
          :height="28"
        />
        <BrandLogo
          class="logo-quiet"
          light="/brand/ufn-on-light.svg"
          dark="/brand/ufn-on-dark.svg"
          :alt="t('brand.ufn')"
          :height="28"
        />
      </div>
    </Container>
  </footer>
</template>

<style scoped>
.logo-quiet {
  filter: grayscale(1);
  opacity: 0.7;
}
</style>

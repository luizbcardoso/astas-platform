<script setup lang="ts">
import { useI18n } from "vue-i18n";
import BrandLogo from "@/components/BrandLogo.vue";
import { Container } from "@/ui/container";

/** One quiet row at every width (D88): credit with the Overclock logo on one side, the UFN logo on the other, grey. */
const { t } = useI18n();
</script>

<template>
  <footer class="border-t border-border bg-background py-6">
    <Container class="flex flex-nowrap items-center justify-between gap-3">
      <p
        data-footer-item
        class="flex min-w-0 items-center gap-1.5 text-[0.75rem] whitespace-nowrap text-muted-foreground tablet:gap-2 tablet:text-body-sm"
      >
        <span>{{ t("footer.credit") }}</span>
        <BrandLogo
          class="logo-quiet h-[clamp(0.625rem,4vw,1rem)] w-auto shrink-0"
          light="/brand/overclock-horizontal-on-light.svg"
          dark="/brand/overclock-horizontal-on-dark.svg"
          :alt="t('brand.overclock')"
        />
      </p>
      <BrandLogo
        data-footer-item
        class="logo-quiet h-[clamp(1.125rem,7vw,1.75rem)] w-auto shrink-0"
        light="/brand/ufn-on-light.svg"
        dark="/brand/ufn-on-dark.svg"
        :alt="t('brand.ufn')"
      />
    </Container>
  </footer>
</template>

<style scoped>
.logo-quiet {
  filter: grayscale(1);
  opacity: 0.7;
}
</style>

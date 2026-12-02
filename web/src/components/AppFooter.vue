<script setup lang="ts">
import { useI18n } from "vue-i18n";
import BrandLogo from "@/components/BrandLogo.vue";

/** Content of the App Shell footer (D96): the shell stacks it on phones and puts it in one row from 768 px. */
const { t } = useI18n();
</script>

<template>
  <p class="flex items-center gap-2">
    <span>{{ t("footer.credit") }}</span>
    <BrandLogo class="logo-quiet h-4 w-auto" light="/brand/overclock-horizontal-on-light.svg" dark="/brand/overclock-horizontal-on-dark.svg" :alt="t('brand.overclock')" />
  </p>
  <BrandLogo class="logo-quiet h-7 w-auto self-start tablet:self-auto" light="/brand/ufn-on-light.svg" dark="/brand/ufn-on-dark.svg" :alt="t('brand.ufn')" />
</template>

<style scoped>
.logo-quiet {
  filter: grayscale(1);
  opacity: 0.7;
}
</style>

<script setup lang="ts">
import { useI18n } from "vue-i18n";
import BrandLogo from "@/components/BrandLogo.vue";

/** The product's mark, small and secondary to the program's identity (D89). */
const { t } = useI18n();
</script>

<template>
  <div class="opacity-80">
    <BrandLogo
      light="/brand/astas/astas-horizontal-solid-on-light.svg"
      dark="/brand/astas/astas-horizontal-solid-on-dark.svg"
      :alt="t('app.name')"
      class="h-5 w-auto"
    />
  </div>
</template>

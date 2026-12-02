<script setup lang="ts">
import { useI18n } from "vue-i18n";
import BrandLogo from "@/components/BrandLogo.vue";
import type { Program } from "@/api";
import { localized, type Language } from "@/i18n";
import { SiteFooter } from "@/ui/site-footer";

defineProps<{ program?: Program }>();
const { t, locale } = useI18n();
</script>

<template>
  <SiteFooter :copyright="t('footer.credit')" class="border-t border-border">
    <template #logo>
      <div class="flex flex-wrap items-center gap-6">
        <BrandLogo
          v-if="program?.logo?.on_light && program.logo.on_dark"
          :light="`/${program.logo.on_light}`"
          :dark="`/${program.logo.on_dark}`"
          :alt="localized(program.name, locale as Language).text"
          :height="40"
        />
        <BrandLogo light="/brand/ufn-on-light.svg" dark="/brand/ufn-on-dark.svg" :alt="t('brand.ufn')" :height="40" />
        <BrandLogo
          light="/brand/overclock-horizontal-on-light.svg"
          dark="/brand/overclock-horizontal-on-dark.svg"
          :alt="t('brand.overclock')"
          :height="24"
        />
      </div>
    </template>
  </SiteFooter>
</template>

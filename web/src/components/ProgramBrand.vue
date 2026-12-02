<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import type { Program } from "@/api";
import BrandLogo from "@/components/BrandLogo.vue";
import { localized, type Language } from "@/i18n";

/** The program's identity at the top left of every screen (D89); the acronym stands in where the logo would be too small. */
const props = defineProps<{ program?: Program; logoClass?: string; narrowAcronym?: boolean }>();
const { locale } = useI18n();
const name = computed(() => localized(props.program?.name, locale.value as Language));
const logo = computed(() => props.program?.logo);
</script>

<template>
  <span v-if="program" class="flex min-w-0 items-center">
    <BrandLogo
      v-if="logo?.on_light && logo.on_dark"
      :light="`/${logo.on_light}`"
      :dark="`/${logo.on_dark}`"
      :alt="name.text"
      :class="[logoClass, narrowAcronym ? 'max-[359.98px]:hidden' : '']"
    />
    <span
      v-if="!logo?.on_light || narrowAcronym"
      class="truncate text-action-md font-semibold"
      :class="logo?.on_light ? 'min-[360px]:hidden' : ''"
    >
      <abbr :title="name.text" class="no-underline">{{ program.acronym }}</abbr>
    </span>
  </span>
</template>

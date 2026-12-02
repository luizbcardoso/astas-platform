<script setup lang="ts">
import { FileText, Globe, House, Info, Shapes } from "@lucide/vue";
import { computed, provide, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute, useRouter } from "vue-router";
import { api, NotFound, type Program } from "@/api";
import AppFooter from "@/components/AppFooter.vue";
import BrandLogo from "@/components/BrandLogo.vue";
import InviteLink from "@/components/InviteLink.vue";
import LanguageSelect from "@/components/LanguageSelect.vue";
import ShellLink from "@/components/ShellLink.vue";
import ThemeSwitch from "@/components/ThemeSwitch.vue";
import { useMediaQuery } from "@/composables/useMediaQuery";
import { usePageTitle } from "@/composables/usePageTitle";
import { localized, type Language } from "@/i18n";
import NotFoundPage from "@/pages/NotFoundPage.vue";
import { PROGRAM } from "@/program";
import { Alert } from "@/ui/alert";
import { AppShellSidebar, type AppShellNavGroup } from "@/ui/app-shell";
import { Button } from "@/ui/button";
import { Skeleton } from "@/ui/skeleton";

/** FUSE App Shell (D96): sidebar from 1280 px, the same sidebar as a drawer below it. */
const { t, locale } = useI18n();
const route = useRoute();
const router = useRouter();
const isPhone = useMediaQuery("(max-width: 767.98px)");

const program = ref<Program>();
const state = ref<"loading" | "ready" | "missing" | "error">("loading");
provide(PROGRAM, program);

async function load() {
  state.value = "loading";
  try {
    program.value = await api.program(String(route.params.slug));
    state.value = "ready";
  } catch (error) {
    state.value = error instanceof NotFound ? "missing" : "error";
  }
}
watch(() => route.params.slug, load, { immediate: true });

usePageTitle(computed(() => program.value?.acronym));
const name = computed(() => localized(program.value?.name, locale.value as Language));

const to = (name: string) => ({ name, params: { slug: route.params.slug }, query: route.query.lang ? { lang: route.query.lang } : {} });
const SECTIONS = [
  { name: "home", label: "nav.home", icon: House, also: [] as string[] },
  { name: "topics", label: "nav.topics", icon: Shapes, also: ["topic"] },
  { name: "works", label: "nav.works", icon: FileText, also: ["work"] },
  { name: "world", label: "nav.world", icon: Globe, also: [] },
  { name: "method", label: "nav.method", icon: Info, also: [] },
];
const navigation = computed<AppShellNavGroup[]>(() => [{
  items: SECTIONS.map((section) => ({
    label: t(section.label),
    href: router.resolve(to(section.name)).href,
    icon: section.icon,
    active: route.name === section.name || section.also.includes(String(route.name)),
  })),
}]);
</script>

<template>
  <NotFoundPage v-if="state === 'missing'" />

  <AppShellSidebar
    v-else
    :navigation="navigation"
    :link-as="ShellLink"
    :navigation-label="t('a11y.sections')"
    class="text-foreground"
  >
    <template #logo>
      <div class="flex items-center justify-between gap-2">
        <RouterLink :to="to('home')" class="rounded-md focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none">
          <BrandLogo light="/brand/astas/astas-horizontal-solid-on-light.svg" dark="/brand/astas/astas-horizontal-solid-on-dark.svg" :alt="t('app.name')" class="h-7 w-auto" />
        </RouterLink>
        <ThemeSwitch />
      </div>
    </template>

    <template #breadcrumb>
      <p v-if="program" class="truncate text-body-sm font-medium text-muted-foreground" :lang="name.lang">{{ name.text }}</p>
    </template>

    <template #header-actions>
      <InviteLink v-if="program?.survey_url" :href="program.survey_url" :short="isPhone" />
    </template>

    <template #sidebar-footer>
      <LanguageSelect class="w-full" />
    </template>

    <div id="conteudo" tabindex="-1" class="flex flex-col gap-8 outline-none">
      <div v-if="state === 'loading'" class="flex flex-col gap-4" aria-busy="true">
        <Skeleton class="h-9 w-2/3" />
        <Skeleton class="h-24 w-full" />
      </div>
      <Alert v-else-if="state === 'error'" variant="soft" intent="danger" role="alert">
        {{ t("errors.load") }}
        <Button variant="link" size="sm" @click="load">{{ t("errors.retry") }}</Button>
      </Alert>
      <template v-else>
        <Alert v-if="program && !program.is_validated" variant="soft" intent="info">{{ t("programs.notValidated") }}</Alert>
        <RouterView />
      </template>
    </div>

    <template #footer>
      <AppFooter />
    </template>
  </AppShellSidebar>
</template>

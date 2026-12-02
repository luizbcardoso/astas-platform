<script setup lang="ts">
import { FileText, Globe, House, Info, Menu, Shapes } from "@lucide/vue";
import { computed, provide, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute } from "vue-router";
import { api, NotFound, type Program } from "@/api";
import AppFooter from "@/components/AppFooter.vue";
import BrandLogo from "@/components/BrandLogo.vue";
import InviteLink from "@/components/InviteLink.vue";
import SettingsControls from "@/components/SettingsControls.vue";
import { useMediaQuery } from "@/composables/useMediaQuery";
import { usePageTitle } from "@/composables/usePageTitle";
import { localized, type Language } from "@/i18n";
import NotFoundPage from "@/pages/NotFoundPage.vue";
import { PROGRAM } from "@/program";
import { Alert } from "@/ui/alert";
import { Button } from "@/ui/button";
import {
  Navbar,
  NavbarActions,
  NavbarBrand,
  NavbarMobileLink,
  NavbarMobileMenu,
  NavbarNav,
  NavbarLink,
  NavbarTrigger,
} from "@/ui/navbar";
import { Sheet, SheetContent, SheetTrigger } from "@/ui/sheet";
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
} from "@/ui/sidebar";
import { Skeleton } from "@/ui/skeleton";

const { t, locale } = useI18n();
const route = useRoute();
const isDesktop = useMediaQuery("(min-width: 1280px)");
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

const menuOpen = ref(false);
const moreOpen = ref(false);
watch(() => route.fullPath, () => {
  menuOpen.value = false;
  moreOpen.value = false;
});

const name = computed(() => localized(program.value?.name, locale.value as Language));
usePageTitle(computed(() => program.value?.acronym));

const sections = computed(() => [
  { name: "home", label: t("nav.home"), icon: House },
  { name: "topics", label: t("nav.topics"), icon: Shapes },
  { name: "works", label: t("nav.works"), icon: FileText },
  { name: "world", label: t("nav.world"), icon: Globe },
]);
const method = computed(() => ({ name: "method", label: t("nav.method"), icon: Info }));
const allLinks = computed(() => [...sections.value, method.value]);

const to = (name: string) => ({ name, params: { slug: route.params.slug }, query: route.query.lang ? { lang: route.query.lang } : {} });
const active = (name: string) => route.name === name;
</script>

<template>
  <NotFoundPage v-if="state === 'missing'" />

  <SidebarProvider v-else class="bg-background text-foreground">
    <Sidebar v-if="isDesktop" :label="t('a11y.sections')" class="sticky top-0 h-svh">
      <SidebarHeader>
        <RouterLink :to="to('home')" class="flex items-center gap-2 rounded-md focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none">
          <BrandLogo
            light="/brand/astas/astas-horizontal-solid-on-light.svg"
            dark="/brand/astas/astas-horizontal-solid-on-dark.svg"
            :alt="t('app.name')"
            :height="32"
          />
        </RouterLink>
      </SidebarHeader>
      <SidebarContent>
        <SidebarGroup>
          <SidebarMenu>
            <SidebarMenuItem v-for="link in allLinks" :key="link.name">
              <SidebarMenuButton as-child :active="active(link.name)">
                <RouterLink :to="to(link.name)">
                  <component :is="link.icon" aria-hidden="true" />
                  <span>{{ link.label }}</span>
                </RouterLink>
              </SidebarMenuButton>
            </SidebarMenuItem>
          </SidebarMenu>
        </SidebarGroup>
      </SidebarContent>
      <SidebarFooter>
        <SettingsControls stacked />
      </SidebarFooter>
    </Sidebar>

    <div class="flex min-w-0 flex-1 flex-col" :class="isPhone ? 'pb-[calc(4.5rem+env(safe-area-inset-bottom))]' : ''">
      <Navbar v-if="!isDesktop && !isPhone" v-model:open="menuOpen" variant="fixed">
        <NavbarTrigger :aria-label="t('a11y.sections')" class="min-h-11 min-w-11" />
        <NavbarBrand>
          <RouterLink :to="to('home')" class="rounded-md focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none">
            <BrandLogo
              light="/brand/astas/astas-horizontal-solid-on-light.svg"
              dark="/brand/astas/astas-horizontal-solid-on-dark.svg"
              :alt="t('app.name')"
              :height="28"
            />
          </RouterLink>
        </NavbarBrand>
        <NavbarNav>
          <NavbarLink v-for="link in allLinks" :key="link.name" as-child :active="active(link.name)">
            <RouterLink :to="to(link.name)">{{ link.label }}</RouterLink>
          </NavbarLink>
        </NavbarNav>
        <NavbarActions>
          <InviteLink v-if="program?.survey_url" :href="program.survey_url" />
          <SettingsControls />
        </NavbarActions>
        <template #menu>
          <NavbarMobileMenu>
            <NavbarMobileLink v-for="link in allLinks" :key="link.name" as-child :active="active(link.name)">
              <RouterLink :to="to(link.name)" class="min-h-11">
                <component :is="link.icon" aria-hidden="true" />
                <span>{{ link.label }}</span>
              </RouterLink>
            </NavbarMobileLink>
          </NavbarMobileMenu>
        </template>
      </Navbar>

      <header v-if="isPhone" class="sticky top-0 z-40 flex flex-wrap items-center gap-2 border-b border-border bg-background/95 px-3 py-2 backdrop-blur">
        <RouterLink :to="to('home')" class="flex min-h-11 min-w-11 items-center rounded-md focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none">
          <BrandLogo
            light="/brand/astas/astas-icon-solid-on-light.svg"
            dark="/brand/astas/astas-icon-solid-on-dark.svg"
            :alt="t('app.name')"
            :height="28"
            :width="28"
          />
        </RouterLink>
        <span class="min-w-0 flex-1 truncate text-action-md font-semibold">{{ program?.acronym }}</span>
        <InviteLink v-if="program?.survey_url" :href="program.survey_url" short />
        <Sheet v-model:open="moreOpen">
          <SheetTrigger as-child>
            <Button variant="ghost" size="md" class="min-h-11 min-w-11" :icon-leading="Menu">{{ t("nav.more") }}</Button>
          </SheetTrigger>
          <SheetContent side="right" :title="t('nav.more')" :description="t('a11y.settings')">
            <nav :aria-label="t('nav.more')" class="flex flex-col gap-2">
              <Button as-child variant="ghost" class="min-h-11 justify-start" :icon-leading="Info">
                <RouterLink :to="to('method')">{{ t("nav.method") }}</RouterLink>
              </Button>
            </nav>
            <SettingsControls stacked />
          </SheetContent>
        </Sheet>
      </header>

      <header v-if="isDesktop" class="flex flex-wrap items-center justify-between gap-4 border-b border-border px-8 py-4">
        <p class="text-heading-6 font-semibold" :lang="name.lang">{{ name.text }}</p>
        <InviteLink v-if="program?.survey_url" :href="program.survey_url" />
      </header>

      <main id="conteudo" tabindex="-1" class="w-full max-w-6xl flex-1 px-4 py-6 md:px-8">
        <div v-if="state === 'loading'" class="flex flex-col gap-4" aria-busy="true">
          <Skeleton class="h-9 w-2/3" />
          <Skeleton class="h-24 w-full" />
        </div>
        <Alert v-else-if="state === 'error'" variant="soft" intent="danger" role="alert">
          {{ t("errors.load") }}
          <Button variant="link" size="sm" @click="load">{{ t("errors.retry") }}</Button>
        </Alert>
        <template v-else>
          <Alert v-if="program && !program.is_validated" variant="soft" intent="info" class="mb-6">
            {{ t("programs.notValidated") }}
          </Alert>
          <RouterView />
        </template>
      </main>

      <AppFooter :program="program" />

      <nav
        v-if="isPhone"
        :aria-label="t('a11y.sections')"
        class="fixed inset-x-0 bottom-0 z-40 grid grid-cols-4 border-t border-border bg-background pb-[env(safe-area-inset-bottom)]"
      >
        <Button
          v-for="link in sections"
          :key="link.name"
          as-child
          variant="ghost"
          :class="[
            'h-auto min-h-14 flex-col gap-0.5 rounded-none px-1 text-caption',
            active(link.name) ? 'text-primary-text' : 'text-muted-foreground',
          ]"
        >
          <RouterLink :to="to(link.name)">
            <component :is="link.icon" aria-hidden="true" />
            <span class="max-w-full truncate">{{ link.label }}</span>
          </RouterLink>
        </Button>
      </nav>
    </div>
  </SidebarProvider>
</template>

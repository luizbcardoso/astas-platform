<script setup lang="ts">
import { ExternalLink } from "@lucide/vue";
import { computed, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { api } from "@/api";
import PageState from "@/components/PageState.vue";
import TopicTag from "@/components/TopicTag.vue";
import WorkItem from "@/components/WorkItem.vue";
import { useDashboard } from "@/composables/useDashboard";
import { useResource } from "@/composables/useResource";
import { Badge } from "@/ui/badge";
import { Breadcrumb, BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage, BreadcrumbSeparator } from "@/ui/breadcrumb";
import { Button } from "@/ui/button";
import { DescriptionDetails, DescriptionItem, DescriptionList, DescriptionTerm } from "@/ui/description-list";

const { t, slug, to, language, degree } = useDashboard();
const route = useRoute();
const id = computed(() => String(route.params.id));
const { data, state, reload } = useResource(() => [slug.value, id.value], () => api.work(slug.value, id.value));
const expanded = ref(false);
watch(id, () => (expanded.value = false));

const english = computed(() => language.value === "en");
const abstract = computed(() => (english.value && data.value?.abstract_en ? data.value.abstract_en : data.value?.abstract_pt) ?? data.value?.abstract_en ?? "");
const abstractLang = computed(() => (english.value && data.value?.abstract_en) || !data.value?.abstract_pt ? "en" : "pt-BR");
const keywords = computed(() => (english.value && data.value?.keywords_en.length ? data.value.keywords_en : data.value?.keywords_pt) ?? []);
</script>

<template>
  <article class="flex flex-col gap-8">
    <Breadcrumb>
      <BreadcrumbList>
        <BreadcrumbItem>
          <BreadcrumbLink as-child><RouterLink :to="to('works')">{{ t("pages.works") }}</RouterLink></BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator />
        <BreadcrumbItem><BreadcrumbPage>{{ t("works.one") }}</BreadcrumbPage></BreadcrumbItem>
      </BreadcrumbList>
    </Breadcrumb>

    <PageState :state="state" @retry="reload" />
    <template v-if="state === 'ready' && data">
      <header class="flex max-w-prose flex-col gap-2">
        <p class="text-body-sm font-medium text-muted-foreground">{{ degree(data.degree) }}<template v-if="data.year"> · {{ data.year }}</template></p>
        <h1 tabindex="-1" class="text-heading-5 font-semibold text-balance tablet:text-heading-3" lang="pt-BR">{{ data.title }}</h1>
        <p v-if="data.title_en" class="text-body-md text-muted-foreground" lang="en">
          {{ data.title_en }}<Badge v-if="data.ai.title_en" variant="soft" intent="neutral" size="sm" class="ml-2 align-middle">{{ t("works.aiTranslation") }}</Badge>
        </p>
      </header>

      <div class="flex flex-wrap gap-3">
        <Button v-if="data.source_url" as="a" :href="data.source_url" target="_blank" rel="noopener" variant="outline" class="min-h-11" :icon-trailing="ExternalLink">
          {{ t("works.openTede") }}<span class="sr-only">{{ t("a11y.newTab") }}</span>
        </Button>
        <Badge v-if="data.access === 'embargoed'" variant="soft" intent="warning" class="self-center">{{ t("works.embargoed") }}</Badge>
      </div>

      <DescriptionList class="max-w-2xl">
        <DescriptionItem>
          <DescriptionTerm>{{ t("works.author") }}</DescriptionTerm>
          <DescriptionDetails>{{ data.authors.join(", ") }}</DescriptionDetails>
        </DescriptionItem>
        <DescriptionItem v-if="data.advisors.length">
          <DescriptionTerm>{{ t("works.advisor") }}</DescriptionTerm>
          <DescriptionDetails>{{ data.advisors.join(", ") }}</DescriptionDetails>
        </DescriptionItem>
        <DescriptionItem v-if="data.co_advisors.length">
          <DescriptionTerm>{{ t("works.coAdvisor") }}</DescriptionTerm>
          <DescriptionDetails>{{ data.co_advisors.join(", ") }}</DescriptionDetails>
        </DescriptionItem>
        <DescriptionItem v-if="data.committee.length">
          <DescriptionTerm>{{ t("works.committee") }}</DescriptionTerm>
          <DescriptionDetails>{{ data.committee.join(", ") }}</DescriptionDetails>
        </DescriptionItem>
      </DescriptionList>

      <section v-if="keywords.length" class="flex flex-col gap-3" aria-labelledby="keywords">
        <h2 id="keywords" class="text-heading-6 font-semibold">{{ t("works.keywords") }}</h2>
        <ul class="flex flex-wrap gap-2" :lang="english && data.keywords_en.length ? 'en' : 'pt-BR'">
          <li v-for="word in keywords" :key="word"><Badge variant="modern" intent="neutral">{{ word }}</Badge></li>
        </ul>
      </section>

      <section v-if="abstract" class="flex max-w-prose flex-col gap-3" aria-labelledby="abstract">
        <h2 id="abstract" class="text-heading-6 font-semibold">{{ t("works.abstract") }}</h2>
        <p id="resumo" class="text-body-md" :class="expanded ? '' : 'line-clamp-5'" :lang="abstractLang">{{ abstract }}</p>
        <Button variant="link" class="min-h-11 self-start px-0" aria-controls="resumo" :aria-expanded="expanded" @click="expanded = !expanded">
          {{ expanded ? t("works.less") : t("works.more") }}
        </Button>
      </section>

      <section class="flex flex-col gap-3" aria-labelledby="topics">
        <h2 id="topics" class="text-heading-6 font-semibold">{{ t("works.topics") }}</h2>
        <ul class="flex flex-col gap-2">
          <li v-for="topic in data.topics" :key="topic.code" class="flex flex-wrap items-baseline gap-2">
            <TopicTag :code="topic.code" :label="topic.label" />
            <Badge variant="soft" intent="neutral" size="sm">{{ topic.primary ? t("works.primary") : t("works.secondary") }}</Badge>
          </li>
        </ul>
        <p v-if="data.openalex.length" class="text-body-sm text-muted-foreground">
          {{ t("works.openalex") }} <span lang="en">{{ data.openalex.join(" › ") }}</span>
        </p>
      </section>

      <section v-if="data.similar.length" class="flex flex-col gap-2" aria-labelledby="similar">
        <h2 id="similar" class="text-heading-6 font-semibold">{{ t("works.similar") }}</h2>
        <p class="max-w-prose text-body-sm text-muted-foreground">{{ t("works.similarNote") }}</p>
        <ul>
          <WorkItem v-for="work in data.similar" :key="work.id" :work="work" />
        </ul>
      </section>
    </template>
  </article>
</template>

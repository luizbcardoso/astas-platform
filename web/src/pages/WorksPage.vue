<script setup lang="ts">
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { api } from "@/api";
import PageState from "@/components/PageState.vue";
import SearchForm from "@/components/SearchForm.vue";
import TopicTag from "@/components/TopicTag.vue";
import WorkItem from "@/components/WorkItem.vue";
import { useDashboard } from "@/composables/useDashboard";
import { useResource } from "@/composables/useResource";
import { EmptyState } from "@/ui/empty-state";
import { Pagination } from "@/ui/pagination";
import { Select } from "@/ui/select";

/** Filters live in the URL, so a search can be shared and the back button works. */
const { t, slug, to, text, number } = useDashboard();
const route = useRoute();
const router = useRouter();
const param = (key: string) => (typeof route.query[key] === "string" ? String(route.query[key]) : "");
const filters = computed(() => ({ q: param("q"), topic: param("topic"), degree: param("degree"), page: Number(param("page")) || 1 }));
const { data, state, reload } = useResource(() => JSON.stringify(filters.value), () => api.works(slug.value, filters.value));
const topicsLoad = useResource(slug, () => api.topics(slug.value));

function update(key: string, value: string | number | undefined) {
  const query = { ...route.query, [key]: value || undefined, ...(key === "page" ? {} : { page: undefined }) };
  router.replace({ query });
}

const topicOptions = computed(() => [
  { value: "all", label: t("works.anyTopic") },
  ...(topicsLoad.data.value?.topics ?? [])
    .slice()
    .sort((a, b) => a.code.localeCompare(b.code))
    .map((topic) => ({ value: topic.code, label: `${topic.code} · ${text(topic.label).text}` })),
]);
const degreeOptions = computed(() => [
  { value: "all", label: t("works.degree.all") },
  { value: "master", label: t("works.degree.master") },
  { value: "doctorate", label: t("works.degree.doctorate") },
]);
const page = computed({ get: () => filters.value.page, set: (value: number) => update("page", value > 1 ? value : undefined) });
</script>

<template>
  <article class="flex flex-col gap-8">
    <header class="flex max-w-prose flex-col gap-2">
      <h1 tabindex="-1" class="text-heading-4 font-semibold tablet:text-heading-2">{{ t("pages.works") }}</h1>
      <p class="text-body-lg text-muted-foreground">{{ t("works.lead") }}</p>
    </header>

    <SearchForm :initial="filters.q" />

    <div class="grid max-w-2xl grid-cols-1 gap-4 min-[480px]:grid-cols-2">
      <Select id="filtro-topico" :label="t('works.topicFilter')" :options="topicOptions" :model-value="filters.topic || 'all'" @update:model-value="(value) => update('topic', value === 'all' ? undefined : value)" />
      <Select id="filtro-tipo" :label="t('works.degreeFilter')" :options="degreeOptions" :model-value="filters.degree || 'all'" @update:model-value="(value) => update('degree', value === 'all' ? undefined : value)" />
    </div>

    <PageState :state="state" @retry="reload" />
    <template v-if="state === 'ready' && data">
      <section v-if="filters.q && data.topics.length" class="flex flex-col gap-3" aria-labelledby="where">
        <h2 id="where" class="text-heading-6 font-semibold">{{ t("works.whereTerm", { q: filters.q }) }}</h2>
        <ul class="flex flex-col gap-2">
          <li v-for="item in data.topics" :key="item.code" class="flex flex-wrap items-baseline gap-x-2">
            <TopicTag :code="item.code" :label="item.label" />
            <span class="text-body-sm tabular-nums text-muted-foreground">{{ t("topics.size", item.works) }}</span>
          </li>
        </ul>
      </section>

      <section class="flex flex-col gap-2" aria-labelledby="results">
        <h2 id="results" class="text-heading-6 font-semibold" aria-live="polite">{{ t("works.results", { n: number(data.total) }, data.total) }}</h2>
        <ul v-if="data.items.length">
          <WorkItem v-for="work in data.items" :key="work.id" :work="work" />
        </ul>
        <EmptyState v-else :title="t('works.emptyTitle')" :description="t('works.emptyText')" bordered />
        <Pagination v-if="data.total > data.page_size" v-model="page" :total="data.total" :items-per-page="data.page_size" variant="spread" class="mt-4" />
      </section>
      <p v-if="filters.q" class="text-body-sm text-muted-foreground">
        {{ t("works.inviteSearch") }}
        <RouterLink :to="to('topics')" class="underline underline-offset-4">{{ t("pages.topics") }}</RouterLink>
      </p>
    </template>
  </article>
</template>

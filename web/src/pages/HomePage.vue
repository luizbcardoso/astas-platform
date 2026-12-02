<script setup lang="ts">
import { computed, inject, ref } from "vue";
import { api } from "@/api";
import BrandLogo from "@/components/BrandLogo.vue";
import PageState from "@/components/PageState.vue";
import SearchForm from "@/components/SearchForm.vue";
import TopicTag from "@/components/TopicTag.vue";
import { useDashboard } from "@/composables/useDashboard";
import { useResource } from "@/composables/useResource";
import { BarChart } from "@/charts/bar-chart";
import { Sparkline } from "@/charts/sparkline";
import { PROGRAM } from "@/program";
import { Button } from "@/ui/button";
import { Card } from "@/ui/card";
import { ChartCard } from "@/ui/chart-card";
import { DonutChart } from "@/charts/donut-chart";
import { Tabs, TabsList, TabsTrigger } from "@/ui/tabs";

const { t, slug, to, text, number, percent } = useDashboard();
const program = inject(PROGRAM);
const name = computed(() => text(program?.value?.name));
const mark = computed(() => program?.value?.logo);
const { data, state, reload } = useResource(slug, () => api.overview(slug.value));

const degree = ref<"all" | "master" | "doctorate">("all");
const series = computed(() => {
  const all = [
    { key: "master", name: t("works.degree.master") },
    { key: "doctorate", name: t("works.degree.doctorate") },
  ];
  return degree.value === "all" ? all : all.filter((item) => item.key === degree.value);
});
const degrees = computed(() => [
  { name: t("works.degree.master"), works: data.value?.stats.master ?? 0 },
  { name: t("works.degree.doctorate"), works: data.value?.stats.doctorate ?? 0 },
]);
const featured = computed(() => data.value?.topics.slice(0, 4) ?? []);
const span = (periods: { share: number }[]) => `${percent(periods[0].share)} → ${percent(periods[periods.length - 1].share)}`;
</script>

<template>
  <article class="@container flex flex-col gap-10">
    <div class="flex items-center justify-between gap-6">
      <header class="flex min-w-0 max-w-prose flex-col gap-2">
        <h1 tabindex="-1" class="animate-slide-up text-heading-4 font-semibold text-balance motion-duration-300 tablet:text-heading-2" :lang="name.lang">
          {{ name.text }}
        </h1>
        <p class="text-body-lg text-muted-foreground">{{ t("home.lead") }}</p>
      </header>
      <BrandLogo
        v-if="mark?.vertical_on_light && mark.vertical_on_dark"
        :light="`/${mark.vertical_on_light}`"
        :dark="`/${mark.vertical_on_dark}`"
        alt=""
        class="hidden h-28 w-auto shrink-0 animate-focus opacity-70 motion-duration-300 motion-delay-150 @2xl:block"
      />
    </div>

    <SearchForm />

    <PageState :state="state" @retry="reload" />
    <template v-if="state === 'ready' && data">
      <section :aria-label="t('home.numbers')" class="grid grid-cols-1 gap-6 desktop:grid-cols-3">
        <ChartCard :title="t('home.works')" :description="`${data.stats.first_year}–${data.stats.last_year}`" :heading-level="2">
          <DonutChart :data="degrees" category="name" value="works" :height="180" :arc-width="18" :value-format="number">
            <template #default="{ total }">
              <span class="text-heading-5 font-semibold tabular-nums">{{ number(total) }}</span>
            </template>
          </DonutChart>
          <template #insight>{{ t("home.advisorsInsight", { n: data.stats.advisors }) }}</template>
        </ChartCard>

        <ChartCard :title="t('home.perYear')" :description="t('home.perYearNote')" :heading-level="2" class="desktop:col-span-2">
          <template #actions>
            <Tabs v-model="degree" class="max-w-full">
              <TabsList variant="fill" :aria-label="t('home.degreeFilter')">
                <TabsTrigger value="all" variant="fill" class="min-h-11 tablet:min-h-9">{{ t("works.degree.all") }}</TabsTrigger>
                <TabsTrigger value="master" variant="fill" class="min-h-11 tablet:min-h-9">{{ t("works.degree.master") }}</TabsTrigger>
                <TabsTrigger value="doctorate" variant="fill" class="min-h-11 tablet:min-h-9">{{ t("works.degree.doctorate") }}</TabsTrigger>
              </TabsList>
            </Tabs>
          </template>
          <BarChart :data="data.per_year" x="year" :series="series" :height="240" :value-format="number" />
          <template v-if="data.stats.without_year" #insight>{{ t("home.withoutYear", { n: data.stats.without_year }) }}</template>
        </ChartCard>
      </section>

      <section class="flex flex-col gap-4" aria-labelledby="featured">
        <div class="flex flex-wrap items-end justify-between gap-3">
          <h2 id="featured" class="text-heading-5 font-semibold">{{ t("home.featured") }}</h2>
          <Button as-child variant="link" class="min-h-11 px-0">
            <RouterLink :to="to('topics')">{{ t("home.allTopics", { n: data.topics.length }) }}</RouterLink>
          </Button>
        </div>
        <ul class="grid grid-cols-1 gap-4 tablet:grid-cols-2">
          <li v-for="topic in featured" :key="topic.code">
            <Card class="flex h-full flex-col gap-3 p-5">
              <p class="text-heading-3 font-semibold tabular-nums">{{ topic.code }}</p>
              <TopicTag :code="topic.code" :label="topic.label" :area="topic.area" hide-code />
              <p class="text-body-sm text-muted-foreground">{{ t("topics.size", topic.works) }}</p>
              <div class="flex items-end justify-between gap-4">
                <Sparkline :data="topic.periods.map((p) => p.share)" :height="36" intent="neutral" class="w-32" :label="t('topics.shareLabel', { code: topic.code, values: span(topic.periods) })" />
                <p class="text-body-sm tabular-nums">{{ span(topic.periods) }}</p>
              </div>
            </Card>
          </li>
        </ul>
      </section>

      <section class="flex flex-col gap-4" aria-labelledby="changed">
        <h2 id="changed" class="text-heading-5 font-semibold">{{ t("home.changed") }}</h2>
        <p class="max-w-prose text-body-sm text-muted-foreground">{{ t("home.changedNote", { first: data.periods[0], last: data.periods[data.periods.length - 1] }) }}</p>
        <div class="grid grid-cols-1 gap-6 tablet:grid-cols-2">
          <div v-for="group in (['grew', 'shrank'] as const)" :key="group" class="flex flex-col gap-3">
            <h3 class="text-body-md font-semibold">{{ t(`home.${group}`) }}</h3>
            <ul class="flex flex-col gap-3">
              <li v-for="topic in data[group]" :key="topic.code" class="flex flex-col gap-1">
                <TopicTag :code="topic.code" :label="topic.label" :area="topic.area" />
                <p class="text-body-sm tabular-nums text-muted-foreground">{{ percent(topic.first) }} → {{ percent(topic.last) }}</p>
              </li>
            </ul>
          </div>
        </div>
      </section>
    </template>
  </article>
</template>

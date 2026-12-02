<script setup lang="ts">
import { TrendingDown, TrendingUp } from "@lucide/vue";
import { computed, inject, ref, watch } from "vue";
import { api } from "@/api";
import BrandLogo from "@/components/BrandLogo.vue";
import PageState from "@/components/PageState.vue";
import SearchForm from "@/components/SearchForm.vue";
import TopicTag from "@/components/TopicTag.vue";
import { useDashboard } from "@/composables/useDashboard";
import { useMediaQuery } from "@/composables/useMediaQuery";
import { useResource } from "@/composables/useResource";
import { BarChart } from "@/charts/bar-chart";
import { DonutChart } from "@/charts/donut-chart";
import { Sparkline } from "@/charts/sparkline";
import { PROGRAM } from "@/program";
import { Button } from "@/ui/button";
import { Card } from "@/ui/card";
import { ChartCard } from "@/ui/chart-card";
import { Select } from "@/ui/select";
import { Tabs, TabsList, TabsTrigger } from "@/ui/tabs";

const { t, slug, to, text, number, percent } = useDashboard();
const program = inject(PROGRAM);
const logo = computed(() => program?.value?.logo);
const { data, state, reload } = useResource(slug, () => api.overview(slug.value));
const isPhone = useMediaQuery("(max-width: 767.98px)");

/** The area of the program without the degree words ("Programa de Pós-Graduação em …"); the logo carries the rest. */
const shortName = computed(() => {
  const name = text(program?.value?.name);
  return { ...name, text: name.text.replace(/^(Programa de Pós-Graduação em|Mestrado Acadêmico em|Graduate Program in)\s+/i, "") };
});
const fullName = computed(() => text(program?.value?.name).text);

const degree = ref<"all" | "master" | "doctorate">("all");
const series = computed(() => {
  const all = [
    { key: "master", name: t("works.degree.master") },
    { key: "doctorate", name: t("works.degree.doctorate") },
  ];
  return degree.value === "all" ? all : all.filter((item) => item.key === degree.value);
});

/** On phones the chart opens on the latest period, so the bars stay wide enough to read. */
const period = ref("all");
watch([() => data.value, isPhone], () => {
  if (data.value && isPhone.value && period.value === "all") period.value = data.value.periods[data.value.periods.length - 1];
}, { immediate: true });
const periodOptions = computed(() => [
  { value: "all", label: t("home.allYears") },
  ...(data.value?.periods ?? []).map((name) => ({ value: name, label: name })),
]);
const perYear = computed(() => {
  const rows = data.value?.per_year ?? [];
  if (period.value === "all") return rows;
  const [first, last] = period.value.split("–").map(Number);
  return rows.filter((row) => row.year >= first && row.year <= last);
});

const degrees = computed(() => [
  { name: t("works.degree.master"), works: data.value?.stats.master ?? 0 },
  { name: t("works.degree.doctorate"), works: data.value?.stats.doctorate ?? 0 },
]);
const featured = computed(() => data.value?.topics.slice(0, 4) ?? []);
const span = (periods: { share: number }[]) => `${percent(periods[0].share)} → ${percent(periods[periods.length - 1].share)}`;
</script>

<template>
  <article class="flex flex-col gap-8">
    <header class="flex items-center justify-between gap-6">
      <div class="flex min-w-0 flex-col gap-1">
        <h1 tabindex="-1" class="animate-slide-up text-heading-3 font-semibold motion-duration-300 tablet:text-heading-2" :lang="shortName.lang">
          {{ shortName.text }}<span class="sr-only"> · {{ fullName }}</span>
        </h1>
        <p v-if="data" class="text-body-md text-muted-foreground">
          {{ t("home.lead", { works: number(data.stats.works), topics: data.topics.length, first: data.stats.first_year, last: data.stats.last_year }) }}
        </p>
      </div>
      <BrandLogo
        v-if="logo?.on_light && logo.on_dark"
        :light="`/${logo.on_light}`"
        :dark="`/${logo.on_dark}`"
        alt=""
        class="hidden h-14 w-auto shrink-0 animate-focus motion-duration-300 tablet:block"
      />
    </header>

    <SearchForm />

    <PageState :state="state" @retry="reload" />
    <template v-if="state === 'ready' && data">
      <section :aria-label="t('home.numbers')" class="grid grid-cols-1 gap-6 desktop:grid-cols-3">
        <ChartCard :title="t('home.works')" :value="number(data.stats.works)" :heading-level="2">
          <div class="flex flex-wrap items-center gap-x-5 gap-y-4">
            <DonutChart :data="degrees" category="name" value="works" :height="96" :arc-width="11" :legend="false" :value-format="number" class="w-24 shrink-0" />
            <dl class="grid min-w-36 flex-1 grid-cols-[1fr_auto] gap-x-4 gap-y-2 text-body-sm">
              <template v-for="item in degrees" :key="item.name">
                <dt class="text-muted-foreground">{{ item.name }}</dt>
                <dd class="text-right font-medium tabular-nums">{{ number(item.works) }}</dd>
              </template>
            </dl>
          </div>
          <dl class="mt-5 grid grid-cols-2 gap-4 border-t border-border pt-4 text-body-sm">
            <div class="flex flex-col gap-0.5">
              <dt class="text-muted-foreground">{{ t("home.years") }}</dt>
              <dd class="text-body-lg font-semibold tabular-nums">{{ data.stats.first_year }}–{{ data.stats.last_year }}</dd>
            </div>
            <div class="flex flex-col gap-0.5">
              <dt class="text-muted-foreground">{{ t("home.advisors") }}</dt>
              <dd class="text-body-lg font-semibold tabular-nums">{{ number(data.stats.advisors) }}</dd>
            </div>
          </dl>
        </ChartCard>

        <ChartCard :title="t('home.perYear')" :heading-level="2" class="desktop:col-span-2">
          <template #actions>
            <Tabs v-model="degree" class="max-w-full">
              <TabsList variant="fill" :aria-label="t('home.degreeFilter')">
                <TabsTrigger value="all" variant="fill" class="min-h-11 tablet:min-h-9">{{ t("works.degree.all") }}</TabsTrigger>
                <TabsTrigger value="master" variant="fill" class="min-h-11 tablet:min-h-9">{{ t("works.degree.master") }}</TabsTrigger>
                <TabsTrigger value="doctorate" variant="fill" class="min-h-11 tablet:min-h-9">{{ t("works.degree.doctorate") }}</TabsTrigger>
              </TabsList>
            </Tabs>
            <Select id="periodo" v-model="period" :options="periodOptions" :aria-label="t('home.periodFilter')" class="w-40 max-tablet:[&_button]:min-h-11" />
          </template>
          <BarChart :data="perYear" x="year" :series="series" :height="240" :value-format="number" />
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
              <div class="mt-auto flex items-end justify-between gap-4">
                <Sparkline :data="topic.periods.map((p) => p.share)" :height="36" intent="neutral" class="w-32" :label="t('topics.shareLabel', { code: topic.code, values: span(topic.periods) })" />
                <p class="text-body-sm tabular-nums">{{ span(topic.periods) }}</p>
              </div>
            </Card>
          </li>
        </ul>
      </section>

      <section class="flex flex-col gap-4" aria-labelledby="changed">
        <div class="flex flex-col gap-1">
          <h2 id="changed" class="text-heading-5 font-semibold">{{ t("home.changed") }}</h2>
          <p class="text-body-sm text-muted-foreground">{{ t("home.changedNote", { first: data.periods[0], last: data.periods[data.periods.length - 1] }) }}</p>
        </div>
        <div class="grid grid-cols-1 gap-4 tablet:grid-cols-2">
          <Card v-for="group in (['grew', 'shrank'] as const)" :key="group" class="flex flex-col p-5">
            <h3 class="flex items-center gap-2 text-body-md font-semibold">
              <component :is="group === 'grew' ? TrendingUp : TrendingDown" aria-hidden="true" class="size-4 text-muted-foreground" />
              {{ t(`home.${group}`) }}
            </h3>
            <ul class="mt-2 flex flex-col">
              <li v-for="topic in data[group]" :key="topic.code" class="grid grid-cols-1 gap-1 border-b border-border py-2 last:border-b-0 tablet:grid-cols-[1fr_auto] tablet:items-center tablet:gap-4">
                <TopicTag :code="topic.code" :label="topic.label" :area="topic.area" />
                <p class="pl-[1.125rem] text-body-sm whitespace-nowrap tabular-nums tablet:pl-0 tablet:text-right">
                  <span class="text-muted-foreground">{{ percent(topic.first) }} →</span> <span class="font-semibold">{{ percent(topic.last) }}</span>
                </p>
              </li>
            </ul>
          </Card>
        </div>
      </section>
    </template>
  </article>
</template>

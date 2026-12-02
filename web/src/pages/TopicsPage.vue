<script setup lang="ts">
import { computed, ref } from "vue";
import { api, type Area } from "@/api";
import { AREA_VAR } from "@/areas";
import PageState from "@/components/PageState.vue";
import SearchForm from "@/components/SearchForm.vue";
import TopicTag from "@/components/TopicTag.vue";
import { useDashboard } from "@/composables/useDashboard";
import { useResource } from "@/composables/useResource";
import { Sparkline } from "@/charts/sparkline";
import { Card } from "@/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/ui/table";
import { ToggleGroup, ToggleGroupItem } from "@/ui/toggle";

const { t, slug, number, percent } = useDashboard();
const { data, state, reload } = useResource(slug, () => api.topics(slug.value));

const area = ref<string>("all");
const areas = computed(() => [...new Set((data.value?.topics ?? []).map((topic) => topic.area).filter(Boolean))] as Area[]);
const shown = computed(() => (data.value?.topics ?? []).filter((topic) => area.value === "all" || topic.area === area.value));
const span = (periods: { share: number }[]) => `${percent(periods[0].share)} → ${percent(periods[periods.length - 1].share)}`;
</script>

<template>
  <article class="flex flex-col gap-10">
    <header class="flex max-w-prose flex-col gap-2">
      <h1 tabindex="-1" class="text-heading-4 font-semibold tablet:text-heading-2">{{ t("pages.topics") }}</h1>
      <p class="text-body-lg text-muted-foreground">{{ t("topics.lead") }}</p>
    </header>

    <SearchForm />

    <PageState :state="state" @retry="reload" />
    <template v-if="state === 'ready' && data">
      <section class="flex flex-col gap-4" aria-labelledby="list">
        <div class="flex flex-wrap items-end justify-between gap-3">
          <h2 id="list" class="text-heading-5 font-semibold">{{ t("topics.count", { n: data.topics.length }) }}</h2>
          <ToggleGroup v-model="area" type="single" variant="outline" size="sm" :aria-label="t('topics.areaFilter')" class="flex-wrap">
            <ToggleGroupItem value="all" class="min-h-11">{{ t("topics.allAreas") }}</ToggleGroupItem>
            <ToggleGroupItem v-for="key in areas" :key="key" :value="key" class="min-h-11">
              <span aria-hidden="true" class="size-2.5 rounded-full" :style="{ backgroundColor: AREA_VAR[key] }" />{{ t(`areas.${key}`) }}
            </ToggleGroupItem>
          </ToggleGroup>
        </div>
        <ul class="grid grid-cols-1 gap-4 tablet:grid-cols-2 desktop:grid-cols-3">
          <li v-for="topic in shown" :key="topic.code">
            <Card class="flex h-full flex-col gap-3 p-5">
              <p class="text-heading-3 font-semibold tabular-nums">{{ topic.code }}</p>
              <TopicTag :code="topic.code" :label="topic.label" :area="topic.area" hide-code />
              <p class="text-body-sm text-muted-foreground">
                {{ t("topics.size", topic.works) }} · {{ topic.area ? t(`areas.${topic.area}`) : "" }}
              </p>
              <div class="mt-auto flex items-end justify-between gap-4">
                <Sparkline :data="topic.periods.map((p) => p.share)" :height="36" intent="neutral" class="w-28" :label="t('topics.shareLabel', { code: topic.code, values: span(topic.periods) })" />
                <p class="text-body-sm tabular-nums">{{ span(topic.periods) }}</p>
              </div>
            </Card>
          </li>
        </ul>
      </section>

      <section class="flex flex-col gap-4" aria-labelledby="matrix">
        <h2 id="matrix" class="text-heading-5 font-semibold">{{ t("topics.matrix") }}</h2>
        <p class="max-w-prose text-body-sm text-muted-foreground">{{ t("topics.matrixNote") }}</p>
        <div class="overflow-x-auto">
          <Table class="min-w-[36rem]">
            <TableHeader>
              <TableRow>
                <TableHead scope="col">{{ t("topics.topic") }}</TableHead>
                <TableHead v-for="period in data.periods" :key="period" scope="col" class="text-right tabular-nums">{{ period }}</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              <TableRow v-for="topic in data.topics" :key="topic.code">
                <TableHead scope="row" class="font-normal"><TopicTag :code="topic.code" :area="topic.area" /></TableHead>
                <TableCell v-for="cell in topic.periods" :key="cell.period" class="text-right tabular-nums">
                  {{ number(cell.works) }} <span class="text-muted-foreground">({{ percent(cell.share) }})</span>
                </TableCell>
              </TableRow>
            </TableBody>
          </Table>
        </div>
      </section>
    </template>
  </article>
</template>

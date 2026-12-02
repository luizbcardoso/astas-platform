<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { api } from "@/api";
import InviteLink from "@/components/InviteLink.vue";
import PageState from "@/components/PageState.vue";
import WorkItem from "@/components/WorkItem.vue";
import { useDashboard } from "@/composables/useDashboard";
import { useResource } from "@/composables/useResource";
import { inject } from "vue";
import { PROGRAM } from "@/program";
import { AREA_VAR } from "@/areas";
import { Badge } from "@/ui/badge";
import { Breadcrumb, BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage, BreadcrumbSeparator } from "@/ui/breadcrumb";
import { Card } from "@/ui/card";
import { Pagination } from "@/ui/pagination";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/ui/table";

const { t, slug, to, text, number, percent } = useDashboard();
const route = useRoute();
const program = inject(PROGRAM);
const code = computed(() => String(route.params.code).toUpperCase());
const page = ref(1);
watch(code, () => (page.value = 1));
const { data, state, reload } = useResource(() => [slug.value, code.value, page.value], () => api.topic(slug.value, code.value, page.value));
const label = computed(() => text(data.value?.label));
</script>

<template>
  <article class="flex flex-col gap-10">
    <Breadcrumb>
      <BreadcrumbList>
        <BreadcrumbItem>
          <BreadcrumbLink as-child><RouterLink :to="to('topics')">{{ t("pages.topics") }}</RouterLink></BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator />
        <BreadcrumbItem><BreadcrumbPage>{{ code }}</BreadcrumbPage></BreadcrumbItem>
      </BreadcrumbList>
    </Breadcrumb>

    <PageState :state="state" @retry="reload" />
    <template v-if="state === 'ready' && data">
      <header class="flex max-w-prose flex-col gap-3">
        <p class="flex items-center gap-2 text-heading-3 font-semibold tabular-nums">
          <span v-if="data.area" aria-hidden="true" class="size-3 rounded-full" :style="{ backgroundColor: AREA_VAR[data.area] }" />{{ data.code }}
        </p>
        <h1 tabindex="-1" class="text-heading-4 font-semibold text-balance tablet:text-heading-2" :lang="label.lang">{{ label.text }}</h1>
        <div class="flex flex-wrap items-center gap-2 text-body-sm text-muted-foreground">
          <span>{{ t("topics.size", data.works) }}</span>
          <span v-if="data.area">· {{ t(`areas.${data.area}`) }}</span>
          <Badge variant="soft" intent="neutral" size="sm">{{ t("topics.ai") }}</Badge>
        </div>
      </header>

      <section class="flex flex-col gap-3" aria-labelledby="terms">
        <h2 id="terms" class="text-heading-5 font-semibold">{{ t("topics.terms") }}</h2>
        <p class="text-body-sm text-muted-foreground">{{ t("topics.termsNote") }}</p>
        <ul class="flex flex-wrap gap-2" lang="en">
          <li v-for="term in data.terms" :key="term"><Badge variant="modern" intent="neutral">{{ term }}</Badge></li>
        </ul>
      </section>

      <section class="flex flex-col gap-3" aria-labelledby="evolution">
        <h2 id="evolution" class="text-heading-5 font-semibold">{{ t("topics.evolution") }}</h2>
        <div class="overflow-x-auto">
          <Table class="min-w-[20rem] max-w-xl">
            <TableHeader>
              <TableRow>
                <TableHead scope="col">{{ t("topics.period") }}</TableHead>
                <TableHead scope="col" class="text-right">{{ t("topics.worksCol") }}</TableHead>
                <TableHead scope="col" class="text-right">{{ t("topics.shareCol") }}</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              <TableRow v-for="cell in data.periods" :key="cell.period">
                <TableHead scope="row" class="font-normal tabular-nums">{{ cell.period }}</TableHead>
                <TableCell class="text-right tabular-nums">{{ number(cell.works) }}</TableCell>
                <TableCell class="text-right tabular-nums">{{ percent(cell.share) }}</TableCell>
              </TableRow>
            </TableBody>
          </Table>
        </div>
      </section>

      <section class="flex flex-col gap-3" aria-labelledby="world">
        <h2 id="world" class="text-heading-5 font-semibold">{{ t("topics.world") }}</h2>
        <p class="max-w-prose text-body-sm text-muted-foreground">{{ t("topics.worldNote") }}</p>
        <ul class="flex flex-col gap-3">
          <li v-for="item in data.openalex" :key="item.path.join()" class="flex flex-col gap-0.5">
            <p class="text-body-sm" lang="en">{{ item.path.slice(0, 3).join(" › ") }}</p>
            <p class="text-body-md font-medium" lang="en">{{ item.path[3] }} <span class="font-normal text-muted-foreground" :lang="undefined">· {{ t("topics.size", item.works) }}</span></p>
          </li>
        </ul>
      </section>

      <section class="flex flex-col gap-3" aria-labelledby="works">
        <h2 id="works" class="text-heading-5 font-semibold">{{ t("topics.worksOf", { n: data.total }) }}</h2>
        <ul>
          <WorkItem v-for="work in data.items" :key="work.id" :work="work" hide-topic />
        </ul>
        <Pagination v-if="data.total > data.page_size" v-model="page" :total="data.total" :items-per-page="data.page_size" variant="spread" />
      </section>

      <Card v-if="program?.survey_url" class="flex flex-col items-start gap-3 p-5">
        <p class="max-w-prose text-body-md">{{ t("topics.invite", { code: data.code }) }}</p>
        <InviteLink :href="program.survey_url" />
      </Card>
    </template>
  </article>
</template>

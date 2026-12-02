<script setup lang="ts">
import { computed } from "vue";
import { api } from "@/api";
import PageState from "@/components/PageState.vue";
import TopicTag from "@/components/TopicTag.vue";
import { useDashboard } from "@/composables/useDashboard";
import { useResource } from "@/composables/useResource";
import { BarList } from "@/charts/bar-list";
import { Alert } from "@/ui/alert";

const { t, slug, number } = useDashboard();
const { data, state, reload } = useResource(slug, () => api.world(slug.value));
const topics = useResource(slug, () => api.topics(slug.value));
const topicOf = computed(() => Object.fromEntries((topics.data.value?.topics ?? []).map((topic) => [topic.code, topic])));
</script>

<template>
  <article class="flex flex-col gap-10">
    <header class="flex max-w-prose flex-col gap-2">
      <h1 tabindex="-1" class="text-heading-4 font-semibold tablet:text-heading-2">{{ t("pages.world") }}</h1>
      <p class="text-body-lg text-muted-foreground">{{ t("world.lead") }}</p>
    </header>

    <Alert variant="soft" intent="info" class="max-w-prose">{{ t("world.prototype") }}</Alert>

    <PageState :state="state" @retry="reload" />
    <template v-if="state === 'ready' && data">
      <section class="flex max-w-2xl flex-col gap-3" aria-labelledby="domains">
        <h2 id="domains" class="text-heading-5 font-semibold">{{ t("world.domains") }}</h2>
        <p class="text-body-sm text-muted-foreground">{{ t("world.classified", { n: number(data.classified) }) }}</p>
        <div class="overflow-x-auto">
          <BarList :items="data.domains.map((d) => ({ name: d.name, value: d.works }))" :value-format="number" lang="en" />
        </div>
      </section>

      <section class="flex max-w-2xl flex-col gap-3" aria-labelledby="fields">
        <h2 id="fields" class="text-heading-5 font-semibold">{{ t("world.fields") }}</h2>
        <div class="overflow-x-auto">
          <BarList :items="data.fields.map((f) => ({ name: f.name, value: f.works }))" :value-format="number" :limit="8" lang="en" />
        </div>
      </section>

      <section class="flex flex-col gap-4" aria-labelledby="by-topic">
        <h2 id="by-topic" class="text-heading-5 font-semibold">{{ t("world.byTopic") }}</h2>
        <ul class="grid grid-cols-1 gap-x-8 gap-y-6 tablet:grid-cols-2">
          <li v-for="item in data.topics" :key="item.code" class="flex flex-col gap-2">
            <TopicTag :code="item.code" :label="topicOf[item.code]?.label" :area="topicOf[item.code]?.area" />
            <ul class="flex flex-col gap-1 text-body-sm">
              <li v-for="sub in item.subfields" :key="sub.name" class="flex justify-between gap-4">
                <span lang="en">{{ sub.name }}</span>
                <span class="tabular-nums text-muted-foreground">{{ number(sub.works) }} / {{ number(item.works) }}</span>
              </li>
            </ul>
          </li>
        </ul>
      </section>
    </template>
  </article>
</template>

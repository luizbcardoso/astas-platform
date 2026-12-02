<script setup lang="ts">
import type { WorkCard } from "@/api";
import TopicTag from "@/components/TopicTag.vue";
import { useDashboard } from "@/composables/useDashboard";

const props = defineProps<{ work: WorkCard; note?: string; hideTopic?: boolean }>();
const { to, degree, language } = useDashboard();
</script>

<template>
  <li class="flex flex-col gap-1.5 border-b border-border py-4 last:border-b-0">
    <RouterLink
      :to="to('work', { id: props.work.id })"
      class="rounded-sm text-body-md font-medium text-foreground underline-offset-4 hover:underline focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
      lang="pt-BR"
    >
      {{ props.work.title }}
    </RouterLink>
    <p v-if="language === 'en' && props.work.title_en" class="text-body-sm text-muted-foreground" lang="en">{{ props.work.title_en }}</p>
    <p class="text-body-sm text-muted-foreground">
      {{ props.work.author }}<template v-if="props.work.year"> · {{ props.work.year }}</template> · {{ degree(props.work.degree) }}<template v-if="note"> · {{ note }}</template>
    </p>
    <TopicTag v-if="props.work.topic && !hideTopic" :code="props.work.topic.code" :label="props.work.topic.label" />
  </li>
</template>

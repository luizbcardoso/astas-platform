<script setup lang="ts">
import { Search } from "@lucide/vue";
import { ref, watch } from "vue";
import { useRouter } from "vue-router";
import { useDashboard } from "@/composables/useDashboard";
import { Button } from "@/ui/button";
import { Input } from "@/ui/input";

/** FR-D06: one box, same everywhere; results open on Trabalhos with the topics where the term appears. */
const props = defineProps<{ initial?: string }>();
const emit = defineEmits<{ search: [term: string] }>();
const { t, to } = useDashboard();
const router = useRouter();
const term = ref(props.initial ?? "");
watch(() => props.initial, (value) => (term.value = value ?? ""));

function submit() {
  const value = String(term.value ?? "").trim();
  emit("search", value);
  router.push(to("works", {}, value ? { q: value } : {}));
}
</script>

<template>
  <form role="search" class="flex max-w-2xl flex-col gap-2 tablet:flex-row tablet:items-end" @submit.prevent="submit">
    <Input
      id="busca"
      v-model="term"
      type="search"
      class="flex-1"
      :label="t('search.label')"
      :hint="t('search.hint')"
      :icon-leading="Search"
      :maxlength="100"
      clearable
      :clear-label="t('search.clear')"
    />
    <Button type="submit" size="lg" class="min-h-11 tablet:mb-6">{{ t("search.submit") }}</Button>
  </form>
</template>

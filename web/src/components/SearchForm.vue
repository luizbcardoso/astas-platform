<script setup lang="ts">
import { Search } from "@lucide/vue";
import { ref, watch } from "vue";
import { useRouter } from "vue-router";
import { useDashboard } from "@/composables/useDashboard";
import { Button } from "@/ui/button";
import { Input } from "@/ui/input";
import { Label } from "@/ui/label";

/** FR-D06: one box, same everywhere; results open on Trabalhos with the topics where the term appears. */
const props = defineProps<{ initial?: string }>();
const { t, to } = useDashboard();
const router = useRouter();
const term = ref(props.initial ?? "");
watch(() => props.initial, (value) => (term.value = value ?? ""));

function submit() {
  const value = String(term.value ?? "").trim().slice(0, 100);
  router.push(to("works", {}, value ? { q: value } : {}));
}
</script>

<template>
  <form role="search" class="flex w-full max-w-2xl items-center gap-2" @submit.prevent="submit">
    <Label for="busca" class="sr-only">{{ t("search.label") }}</Label>
    <Input
      id="busca"
      v-model="term"
      type="search"
      class="min-w-0 flex-1 max-tablet:[&>div:first-child]:min-h-11"
      :placeholder="t('search.placeholder')"
      :icon-leading="Search"
      clearable
      :clear-label="t('search.clear')"
    />
    <Button type="submit" class="min-h-11 shrink-0 tablet:min-h-9">{{ t("search.submit") }}</Button>
  </form>
</template>

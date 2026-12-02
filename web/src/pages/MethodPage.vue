<script setup lang="ts">
import { useI18n } from "vue-i18n";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/ui/accordion";

const { t, tm, rt } = useI18n();
const questions = ["name", "data", "topics", "labels", "world", "limits", "privacy"] as const;
</script>

<template>
  <article class="flex max-w-prose flex-col gap-8">
    <header class="flex flex-col gap-2">
      <h1 tabindex="-1" class="text-heading-4 font-semibold tablet:text-heading-2">{{ t("pages.method") }}</h1>
      <p class="text-body-lg text-muted-foreground">{{ t("method.lead") }}</p>
    </header>
    <Accordion type="multiple" class="w-full">
      <AccordionItem v-for="key in questions" :key="key" :value="key">
        <AccordionTrigger class="min-h-11 text-left">{{ t(`method.${key}.q`) }}</AccordionTrigger>
        <AccordionContent>
          <p v-for="(line, index) in tm(`method.${key}.a`)" :key="index" class="mb-3 text-body-md last:mb-0">{{ rt(line) }}</p>
        </AccordionContent>
      </AccordionItem>
    </Accordion>
  </article>
</template>

import type { InjectionKey, Ref } from "vue";
import type { Program } from "@/api";

export const PROGRAM: InjectionKey<Ref<Program | undefined>> = Symbol("program");

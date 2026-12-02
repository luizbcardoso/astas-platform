export { default as SiteFooter } from "./SiteFooter.vue";

export interface SiteFooterColumn {
  title: string;
  links: { label: string; href: string }[];
}

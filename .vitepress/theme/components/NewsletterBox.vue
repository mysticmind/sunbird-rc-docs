<script setup lang="ts">
// The newsletter sign-up box at the end of the home page (from the former GitBook Welcome Aboard page): the
// Sunbird newsletter, shared by all Sunbird products. Shown unless NEWSLETTER in config.mts is false.
import { useData } from 'vitepress'

const { theme } = useData()
</script>

<template>
  <div v-if="theme.newsletter !== false" class="rc-newsletter">
    <div>
      <strong>Stay up to date</strong>
      <span>Releases, events and stories from the Sunbird community, in the Sunbird newsletter.</span>
    </div>
    <a class="rc-newsletter-button" href="https://zcmp.in/9UG8" target="_blank" rel="noopener">Subscribe to the newsletter</a>
  </div>
</template>

<style scoped>
.rc-newsletter {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px 24px;
  margin-top: 32px;
  padding: 20px 24px;
  border-radius: 12px;
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
}
.rc-newsletter strong { display: block; color: var(--vp-c-text-1); font-size: 16px; margin-bottom: 2px; }
.rc-newsletter span { font-size: 14px; }
/* Same look as the hero's main button (beats VitePress's link colour and underline in .vp-doc) */
.vp-doc .rc-newsletter-button {
  display: inline-block;
  padding: 0 20px;
  line-height: 40px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
  color: var(--vp-button-brand-text);
  background: var(--vp-button-brand-bg);
  text-decoration: none;
  transition: background-color 0.25s;
}
.vp-doc .rc-newsletter-button:hover { background: var(--vp-button-brand-hover-bg); color: var(--vp-button-brand-hover-text); }
</style>

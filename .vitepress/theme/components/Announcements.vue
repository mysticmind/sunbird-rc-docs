<script setup lang="ts">
// Announcements in full-width rows just below the header, on the home page only: one row each (up to three), with a
// tag, the text and a link. They are always shown (there is nothing to close). Set them in config.mts
// (ANNOUNCEMENTS). An empty list shows nothing and leaves no gap. The same component as the Sunbird Spark docs.
import { computed } from 'vue'
import { useData, withBase } from 'vitepress'

type Announcement = { tag: string; text: string; link: string; linkText: string }
const { theme, frontmatter } = useData()
// Home page only; every other page has the normal layout, with no space reserved
const items = computed(() =>
  frontmatter.value.layout === 'home' ? ((theme.value.announcements ?? []) as Announcement[]).slice(0, 3) : [])
// A full URL opens in a new tab, as VitePress does for external links in the nav bar
const external = (link: string) => /^https?:\/\//.test(link)
const href = (link: string) => (external(link) ? link : withBase(link))
</script>

<template>
  <div v-if="items.length" class="announcements" :data-rows="items.length" role="region" aria-label="Announcements">
    <p v-for="a in items" :key="a.text" class="announcement">
      <span class="announcement-tag">{{ a.tag }}</span>
      <span class="announcement-text">{{ a.text }}</span>
      <a class="announcement-link" :href="href(a.link)" v-bind="external(a.link) ? { target: '_blank', rel: 'noopener' } : {}">{{ a.linkText }}<span aria-hidden="true"> →</span></a>
    </p>
  </div>
</template>

<style>
/* VitePress reserves --vp-layout-top-height above the nav bar for a banner and moves the page down by it.
   Reserve 40px per announcement row, but keep the nav bar at the very top: the rows sit just below it. */
:root:has(.announcements[data-rows="1"]) { --vp-layout-top-height: 40px; }
:root:has(.announcements[data-rows="2"]) { --vp-layout-top-height: 80px; }
:root:has(.announcements[data-rows="3"]) { --vp-layout-top-height: 120px; }
:root:has(.announcements) .VPNav { top: 0 !important; }
/* On pages with a sidebar, the logo area of the nav bar shows the sidebar through it; with the nav bar moved
   up, give it the sidebar's colour so the column under the logo is one colour */
@media (min-width: 960px) {
  :root:has(.announcements) .VPNavBar.has-sidebar .title { background-color: var(--vp-sidebar-bg-color); }
}
</style>

<style scoped>
.announcements {
  position: fixed;
  top: var(--vp-nav-height);
  left: 0;
  right: 0;
  /* Above the sidebar (25 on wide screens), below the nav bar (30), so its menus open over the announcements */
  z-index: calc(var(--vp-z-index-nav) - 2);
  background: var(--vp-c-bg);
}
.announcement {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  height: 40px;
  margin: 0;
  padding: 0 16px;
  overflow: hidden;
  border-bottom: 1px solid var(--vp-c-divider);
  background: var(--vp-c-brand-soft);
  font-size: 14px;
  white-space: nowrap;
  color: var(--vp-c-text-1);
}
.announcement-tag {
  padding: 1px 8px;
  border-radius: 999px;
  background: var(--vp-c-brand-3);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
}
/* When a row is too long for the screen, the text gives way (ending in "...") and the link stays whole */
.announcement-text { min-width: 0; overflow: hidden; text-overflow: ellipsis; }
.announcement-tag, .announcement-link { flex: none; }
.announcement-link { font-weight: 600; color: var(--vp-c-brand-1); text-decoration: none; }
.announcement-link:hover { text-decoration: underline; }

/* Phones: the text and the link only */
@media (max-width: 639px) {
  .announcement { justify-content: flex-start; gap: 8px; font-size: 13px; }
  .announcement-tag { display: none; }
}
</style>

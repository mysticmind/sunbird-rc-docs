<script setup lang="ts">
// The four types of registries as a vertical timeline: era on the left, a line with a dot per type,
// and the type's title and summary on the right; the order gives the type number, so it is not repeated.
// The current type (Type 4) has the brand-coloured dot.
// Same eras, types and wording as the image it replaces on help/electronic-registries/evolution-electronic-registries.md.
const steps = [
  { era: 'Last century', title: 'Manual and offline', detail: 'Paper records' },
  { era: "80's to early 90's", title: 'Digital but offline', detail: 'Digital registry database, purely for internal use' },
  { era: "90's to early 2000s", title: 'Digital and online, not interoperable', detail: 'Registry data accessible via web portals' },
  { era: 'This decade', title: 'Digital, interoperable, trusted', detail: 'Registry as a service: online, controlled and consented access APIs for the registry' },
]
</script>

<template>
  <ol class="tl" aria-label="Evolution of registries, in four types">
    <li v-for="(s, i) in steps" :key="s.era" class="tl-item" :class="{ 'tl-key': i === steps.length - 1 }">
      <p class="tl-era">{{ s.era }}</p>
      <span class="tl-dot" aria-hidden="true" />
      <div class="tl-body">
        <p class="tl-title">{{ s.title }}</p>
        <p class="tl-detail">{{ s.detail }}</p>
      </div>
    </li>
  </ol>
</template>

<style scoped>
.tl {
  --dot: 12px;
  --rail: 2px;
  margin: 24px 0 !important;
  padding: 0 !important;
  list-style: none;
}
/* era | dot and line | text */
.tl-item {
  position: relative;
  display: grid;
  grid-template-columns: 150px var(--dot) minmax(0, 1fr);
  column-gap: 16px;
  margin: 0 !important;
  padding-bottom: 22px;
}
.tl-item:last-child { padding-bottom: 0; }

/* .vp-doc gives every <p> a margin and a 28px line height; reset it here */
.tl p { margin: 0; line-height: 1.45; }

.tl-era { padding-top: 1px; text-align: right; font-size: 13px; color: var(--vp-c-text-2); }

/* The line runs from each dot down to the next one; the last item has none */
.tl-item:not(:last-child)::before {
  content: "";
  position: absolute;
  top: 18px;
  bottom: -4px;
  left: calc(150px + 16px + (var(--dot) - var(--rail)) / 2);
  width: var(--rail);
  background: var(--vp-c-divider);
}
.tl-dot {
  width: var(--dot);
  height: var(--dot);
  margin-top: 5px;
  border: 2px solid var(--vp-c-text-3);
  border-radius: 50%;
  background: var(--vp-c-bg);
}

.tl-title { font-size: 15px; font-weight: 600; color: var(--vp-c-text-1); }
.tl-detail { margin-top: 2px !important; font-size: 14px; color: var(--vp-c-text-2); }

/* Where registries are today: a filled brand-coloured dot with a soft ring */
.tl-key .tl-dot {
  border-color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-1);
  box-shadow: 0 0 0 4px var(--vp-c-brand-soft);
}
.tl-key .tl-era { color: var(--vp-c-brand-1); font-weight: 600; }

/* Phones: the era moves above the title, and the line runs down the left edge */
@media (max-width: 559px) {
  .tl-item { grid-template-columns: var(--dot) minmax(0, 1fr); column-gap: 14px; }
  .tl-era { grid-column: 2; grid-row: 1; text-align: left; }
  .tl-dot { grid-column: 1; grid-row: 1; }
  .tl-body { grid-column: 2; }
  .tl-item:not(:last-child)::before { left: calc((var(--dot) - var(--rail)) / 2); }
}
</style>

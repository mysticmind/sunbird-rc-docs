<script setup lang="ts">
// Colour key under a Mermaid diagram: a swatch per colour with its meaning. The swatch colours match the
// node colours (classDef) in the diagrams on the two high-level architecture pages.
// Usage in Markdown: <DiagramKey keys="core: Core services, db: Data stores" />
const props = defineProps<{ keys: string }>()
const items = props.keys.split(',').map((k) => {
  const [swatch, ...label] = k.split(':')
  return { swatch: swatch.trim(), label: label.join(':').trim() }
})
</script>

<template>
  <p class="rc-key" role="list" aria-label="Colour key">
    <span v-for="i in items" :key="i.swatch" role="listitem"><i class="swatch" :class="i.swatch" aria-hidden="true" />{{ i.label }}</span>
  </p>
</template>

<style scoped>
.vp-doc .rc-key {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px 18px;
  margin: -4px 0 20px;
  font-size: 13px;
  line-height: 1.5;
  color: var(--vp-c-text-2);
}
.rc-key span { display: inline-flex; align-items: center; gap: 6px; }
.swatch { display: inline-block; width: 14px; height: 14px; border-radius: 3px; border: 1px solid; }
.ingress { background: #fcd9d9; border-color: #c0504d; }
.core { background: #dbe8f6; border-color: #4a7bab; }
.aux { background: #ebe0f5; border-color: #8a63b0; }
.scale { background: #d9f2d9; border-color: #3f8f3f; }
.db { background: #fbeaa5; border-color: #b8962e; }
</style>

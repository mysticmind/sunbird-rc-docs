<script setup lang="ts">
// The release an API page documents, under its title: read from the specs' x-release stamp (written by
// npm run api-docs), so it shows the version the specs were generated from. scripts/api-docs/check.mjs makes sure
// every API page has one and that the stamp matches the current release in versions.json.
// Usage in Markdown: <ApiVersion spec="identity-api" />, or spec="registry-api,keycloak-api" for a page using several.
import { computed } from 'vue'
import { withBase } from 'vitepress'
import { specs } from '../api-specs'

const props = defineProps<{ spec: string }>()
const PRODUCTS: Record<string, string> = { registry: 'Registry', credentials: 'Credentials' }

// One entry per product and version, however many specs the page uses
const releases = computed(() => {
  const seen = new Map<string, { label: string; link: string }>()
  for (const name of props.spec.split(',').map((s) => s.trim())) {
    const r = specs[name]?.['x-release']
    if (!r) continue
    seen.set(`${r.product} ${r.version}`, {
      label: `${PRODUCTS[r.product] ?? r.product} ${r.version}`,
      link: withBase(`/${r.product}/releases/${r.version}`),
    })
  }
  return [...seen.values()]
})
</script>

<template>
  <p v-if="releases.length" class="api-version">
    Documents
    <template v-for="(r, i) in releases" :key="r.label">
      <span v-if="i > 0"> and </span><a :href="r.link"><strong>{{ r.label }}</strong></a>
    </template>
  </p>
</template>

<style scoped>
.vp-doc .api-version { margin: -8px 0 20px; font-size: 14px; color: var(--vp-c-text-2); }
</style>

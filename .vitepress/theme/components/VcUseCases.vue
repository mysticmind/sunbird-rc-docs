<script setup lang="ts">
// Use cases for verifiable credentials, as a visual index of the numbered list under it on
// learn/use-cases.md (Verifiable credentials): the same seven use cases in the same order, each with an icon and examples.
// It replaces a slide of illustrations whose examples (driving licences, land records, teacher credentials,
// proof of skill) are folded into the matching use cases here.
import { icon } from './icons'

const cases = [
  { title: 'Student IDs and certificates', examples: 'Degrees, diplomas, proof of skill and learning', icon: 'graduationCap' },
  { title: 'Healthcare professional credentials', examples: 'Medical licenses and certifications', icon: 'stethoscope' },
  { title: 'Financial services', examples: 'Customer identity, financial licenses', icon: 'wallet' },
  { title: 'Identity management', examples: 'Government IDs, passports, driving licenses, land records', icon: 'idCard' },
  { title: 'Employment', examples: 'Work permits, background checks, teacher credentials', icon: 'briefcase' },
  { title: 'Supply chain', examples: 'Product authenticity and provenance', icon: 'package' },
  { title: 'Civic registration', examples: 'Birth and death certificates', icon: 'landmark' },
]
</script>

<template>
  <div class="uc-wrap">
  <ol class="uc" aria-label="Use cases for verifiable credentials">
    <li v-for="c in cases" :key="c.title">
      <span class="uc-icon" v-html="icon(c.icon, 24, 1.5)" />
      <span class="uc-title">{{ c.title }}</span>
      <span class="uc-examples">{{ c.examples }}</span>
    </li>
  </ol>
  </div>
</template>

<style scoped>
.uc-wrap { container-type: inline-size; }

/* A plain four-column grid, left aligned, so the second row's tiles sit exactly under the first row's */
.uc {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 30px 20px;
  margin: 28px 0 !important;
  padding: 0 !important;
  list-style: none;
}
.uc li {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 6px;
  margin: 0 !important;
}

.uc-icon {
  display: grid;
  place-items: center;
  width: 52px;
  height: 52px;
  margin-bottom: 6px;
  border-radius: 50%;
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
}
.uc-icon :deep(svg) { display: block; }
.uc-title { font-size: 14px; font-weight: 600; line-height: 1.35; color: var(--vp-c-text-1); }
.uc-examples { font-size: 12.5px; line-height: 1.45; color: var(--vp-c-text-2); }

/* Narrow spaces and phones: two per row */
@container (max-width: 579px) {
  .uc { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px 16px; }
}
</style>

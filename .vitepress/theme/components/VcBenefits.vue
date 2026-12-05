<script setup lang="ts">
// The benefits of verifiable credentials, laid out like the original slide: "Verifiable Credentials" in a
// circle in the middle, with four benefits curving down each side of it.
// Same eight benefits as the image it replaces on the Benefits section of learn/verifiable-credentials.md;
// the note under it on that page says which ones depend on how Sunbird RC is set up.
import { icon } from './icons'

const left = [
  { label: 'Shareable', icon: 'share' },
  { label: 'Multimodal: digital and print', icon: 'printer' },
  { label: 'Verifiable online and offline', icon: 'scan' },
  { label: 'Privacy preserving', icon: 'lock' },
]
const right = [
  { label: 'Tamper-evident', icon: 'shieldCheck' },
  { label: 'Builds trust between parties', icon: 'users' },
  { label: 'Instantly verifiable', icon: 'zap' },
  { label: 'Control and data ownership', icon: 'userCheck' },
]
</script>

<template>
  <div class="vb-wrap">
    <div class="vb" role="list" aria-label="Benefits of verifiable credentials">
      <div class="vb-hub" aria-hidden="true">
        <span class="vb-hub-icon" v-html="icon('shieldCheck', 34, 1.5)" />
        <span class="vb-hub-title">Verifiable<br />Credentials</span>
      </div>
      <div v-for="(b, i) in left" :key="b.label" class="vb-item vb-left" :class="{ 'vb-in': i === 0 || i === 3 }" :style="{ gridRow: i + 1 }" role="listitem">
        <span class="vb-label">{{ b.label }}</span>
        <span class="vb-icon" v-html="icon(b.icon, 20)" />
      </div>
      <div v-for="(b, i) in right" :key="b.label" class="vb-item vb-right" :class="{ 'vb-in': i === 0 || i === 3 }" :style="{ gridRow: i + 1 }" role="listitem">
        <span class="vb-icon" v-html="icon(b.icon, 20)" />
        <span class="vb-label">{{ b.label }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.vb-wrap { container-type: inline-size; margin: 28px 0; }
.vb {
  --hub: 200px;
  --curve: 28px; /* how far the top and bottom items step in towards the hub */
  display: grid;
  grid-template-columns: minmax(0, 1fr) var(--hub) minmax(0, 1fr);
  grid-template-rows: repeat(4, auto);
  align-items: center;
  gap: 14px 20px;
}

/* The hub: a soft brand circle with a dashed ring, spanning all four rows */
.vb-hub {
  grid-column: 2;
  grid-row: 1 / span 4;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: var(--hub);
  height: var(--hub);
  border-radius: 50%;
  background: var(--vp-c-brand-soft);
  outline: 1.5px dashed var(--vp-c-brand-1);
  outline-offset: 10px;
  text-align: center;
}
.vb-hub-icon { color: var(--vp-c-brand-1); }
.vb-hub-icon :deep(svg), .vb-icon :deep(svg) { display: block; }
.vb-hub-title { font-size: 17px; font-weight: 700; line-height: 1.25; color: var(--vp-c-brand-1); }

/* A benefit: icon in a ringed circle, label on the side away from the hub */
.vb-item { display: flex; align-items: center; gap: 12px; }
.vb-left { grid-column: 1; justify-content: flex-end; text-align: right; }
.vb-right { grid-column: 3; justify-content: flex-start; }
.vb-left.vb-in { transform: translateX(var(--curve)); }
.vb-right.vb-in { transform: translateX(calc(-1 * var(--curve))); }
.vb-icon {
  flex: none;
  display: grid;
  place-items: center;
  width: 46px;
  height: 46px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 50%;
  background: var(--vp-c-bg);
  color: var(--vp-c-brand-1);
}
.vb-label { font-size: 14px; font-weight: 500; line-height: 1.35; color: var(--vp-c-text-1); }

/* Narrow spaces: the hub on top, the benefits in two columns under it */
@container (max-width: 599px) {
  .vb { --hub: 150px; grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: none; gap: 14px; }
  .vb-hub { grid-column: 1 / -1; grid-row: 1; justify-self: center; margin-bottom: 14px; }
  .vb-hub-title { font-size: 15px; }
  .vb-item { grid-row: auto !important; grid-column: auto; justify-content: flex-start; text-align: left; transform: none !important; }
  .vb-left { flex-direction: row-reverse; justify-content: flex-end; } /* reversed, so flex-end is the left edge */
}
</style>

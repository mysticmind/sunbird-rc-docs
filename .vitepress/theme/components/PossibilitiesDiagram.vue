<script setup lang="ts">
// What people build with Sunbird RC: example registries and the credentials they issue.
// Replaces the "Imagine Possibilities" slide, with the same registries and credentials, in the style of the
// Core Capabilities and Workflow diagrams.
import { icon } from './icons'

const registries = [
  { icon: 'stethoscope', name: 'Doctor registry' },
  { icon: 'graduationCap', name: 'Education registry' },
  { icon: 'wrench', name: 'Skill registry' },
  { icon: 'house', name: 'Property registry' },
  { icon: 'idCard', name: 'National identity registry' },
  { icon: 'sprout', name: 'Farmer registry' },
]

const credentials = [
  'ID credentials',
  "Doctor IDs and credentials",
  'School and teacher IDs',
  'COVID and health certificates',
  'Academic and skill certificates',
  'Employment certificates',
  'Property ownership certificates',
  'Birth and death certificates',
  'Proof of work, rating and earnings',
  'And many more',
]

const svg = (name: string) => icon(name, 22)
</script>

<template>
  <div class="pd-wrap">
    <div class="pd">
      <section class="pd-col" aria-label="Registries you can build">
        <p class="pd-head">Registries you can build</p>
        <ul class="pd-tiles">
          <li v-for="r in registries" :key="r.name">
            <span class="pd-icon" v-html="svg(r.icon)" />
            <span>{{ r.name }}</span>
          </li>
        </ul>
      </section>

      <section class="pd-col" aria-label="Credentials you can issue">
        <p class="pd-head">Credentials you can issue</p>
        <div class="pd-panel">
          <ul class="pd-list">
            <li v-for="c in credentials" :key="c">{{ c }}</li>
          </ul>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.pd-wrap { container-type: inline-size; margin: 24px 0 8px; }
.pd {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 20px;
}

/* .vp-doc gives every <p>, <ul> and <li> margins and a 28px line height; reset them here */
.pd p { margin: 0; line-height: 1.4; }
.pd ul { margin: 0; padding: 0; list-style: none; }
.pd li { margin: 0; }

.pd-col { display: flex; flex-direction: column; gap: 10px; min-width: 0; }

/* Solid header band, matching the Core Capabilities and Workflow diagrams: white text on rust, 5.7:1 */
.pd-head {
  padding: 10px 12px;
  border-radius: 10px;
  background: #a84a2a;
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  text-align: center;
}

/* Registries: a 2 x 3 grid of tiles, each an icon in a brand-coloured ring with its name */
.pd-tiles {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
.pd-tiles li {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 16px 8px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 10px;
  background: var(--vp-c-bg);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  text-align: center;
  font-size: 13.5px;
  font-weight: 500;
  line-height: 1.3;
  color: var(--vp-c-text-1);
}
.pd-icon {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 1.5px solid currentColor;
  border-radius: 50%;
  color: var(--vp-c-brand-1);
}
.pd-icon :deep(svg) { display: block; }

/* Credentials: a list on a line with a dot per item, like the arc on the original slide */
.pd-panel {
  flex: 1;
  padding: 16px 16px 14px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 10px;
  background: var(--vp-c-bg);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}
.pd-list { position: relative; padding-left: 22px !important; }
.pd-list::before {
  content: "";
  position: absolute;
  left: 5px;
  top: 8px;
  bottom: 8px;
  border-left: 1.5px solid var(--vp-c-divider);
}
.pd-list li {
  position: relative;
  padding: 5px 0;
  font-size: 14px;
  line-height: 1.35;
  color: var(--vp-c-text-1);
}
.pd-list li::before {
  content: "";
  position: absolute;
  left: -22px;
  top: 9px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #a84a2a;
  box-shadow: 0 0 0 3px var(--vp-c-bg); /* a gap where the dot sits on the line */
}
.dark .pd-list li::before { background: var(--vp-c-brand-1); }

/* Narrow spaces: the two halves stack */
@container (max-width: 559px) {
  .pd { grid-template-columns: minmax(0, 1fr); }
}
</style>

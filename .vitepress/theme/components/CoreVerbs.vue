<script setup lang="ts">
// The seven core registry verbs, laid out like the original slide: a ring with seven evenly spaced dots,
// each verb at its dot with a short description, and "Sunbird RC, 7 verbs" in the middle.
// Same verbs as the image it replaces on learn/core-capabilities.md; the descriptions are shortened to fit, and
// Authenticate and Claim say what they mean in Sunbird RC (signing in; asking for attestation).
// Drawn as SVG so the positions are exact; narrow screens get the same content as a list instead.
const verbs = [
  { verb: 'Enrol', text: 'Add the actor to the system' },
  { verb: 'Authenticate', text: 'The actor signs in' },
  { verb: 'Attest', text: 'Attestors verify the declared data' },
  { verb: 'Discover', text: 'Others find actors, as visibility allows' },
  { verb: 'Update', text: 'The actor changes their attributes' },
  { verb: 'Claim', text: 'The actor asks for data to be attested' },
  { verb: 'Consent', text: 'The actor approves access to their data' },
]

// Ring geometry in SVG units. Update sits at the bottom (90 degrees); the others follow
// anticlockwise every 360/7 degrees, so the layout is mirrored left and right.
const W = 780, H = 350, CX = 390, CY = 160, R = 118
const points = verbs.map((v, i) => {
  const deg = 90 - (4 - i) * (360 / 7) // i = 4 is Update
  const a = (deg * Math.PI) / 180
  const x = CX + R * Math.cos(a)
  const y = CY + R * Math.sin(a)
  const c = Math.cos(a)
  const anchor = c > 0.2 ? 'start' : c < -0.2 ? 'end' : 'middle'
  const dx = anchor === 'start' ? 16 : anchor === 'end' ? -16 : 0
  const top = Math.sin(a) < -0.6 // labels above the ring sit higher, clear of it
  const bottom = anchor === 'middle'
  const ny = bottom ? y + 30 : top ? y - 20 : y + 5
  return { ...v, x, y, tx: x + dx, ny, dy: ny + 19, anchor }
})
const label = 'The seven core registry verbs. ' + verbs.map((v) => `${v.verb}: ${v.text}.`).join(' ')
</script>

<template>
  <div class="cv-wrap">
    <p class="cv-tagline">Enabler of a single source of truth: live, reusable, trustworthy</p>

    <svg class="cv-ring" :viewBox="`0 0 ${W} ${H}`" role="img" :aria-label="label">
      <circle :cx="CX" :cy="CY" :r="R - 26" class="cv-core" />
      <circle :cx="CX" :cy="CY" :r="R" class="cv-track" />
      <text :x="CX" :y="CY - 8" text-anchor="middle" class="cv-name">Sunbird RC</text>
      <text :x="CX" :y="CY + 24" text-anchor="middle" class="cv-count">7 verbs</text>
      <g v-for="p in points" :key="p.verb">
        <circle :cx="p.x" :cy="p.y" r="7" class="cv-dot" />
        <text :x="p.tx" :y="p.ny" :text-anchor="p.anchor" class="cv-verb">{{ p.verb }}</text>
        <text :x="p.tx" :y="p.dy" :text-anchor="p.anchor" class="cv-text">{{ p.text }}</text>
      </g>
    </svg>

    <ul class="cv-list">
      <li v-for="v in verbs" :key="v.verb"><b>{{ v.verb }}</b>{{ v.text }}</li>
    </ul>
  </div>
</template>

<style scoped>
.cv-wrap { container-type: inline-size; margin: 20px 0 28px; }
.cv-wrap p { margin: 0; line-height: 1.4; }
.cv-tagline { margin-bottom: 4px !important; text-align: center; font-size: 14px; font-weight: 500; color: var(--vp-c-text-2); }

.cv-ring { display: block; width: 100%; max-width: 780px; height: auto; margin: 0 auto; overflow: visible; }
.cv-core { fill: var(--vp-c-brand-soft); }
.cv-track { fill: none; stroke: var(--vp-c-brand-1); stroke-width: 1.5; stroke-dasharray: 4 5; }
.cv-dot { fill: var(--vp-c-brand-1); stroke: var(--vp-c-bg); stroke-width: 3; }
.cv-name { font-size: 15px; font-weight: 600; fill: var(--vp-c-text-2); }
.cv-count { font-size: 28px; font-weight: 800; fill: var(--vp-c-brand-1); }
.cv-verb { font-size: 17px; font-weight: 700; fill: var(--vp-c-brand-1); }
.cv-text { font-size: 13.5px; fill: var(--vp-c-text-2); }

/* The list version, for narrow spaces where the ring's text would be too small to read */
.cv-list { display: none; margin: 14px 0 0 !important; padding: 0 !important; list-style: none; }
.cv-list li { margin: 0 0 10px !important; font-size: 14px; color: var(--vp-c-text-2); }
.cv-list b { display: block; font-size: 15px; color: var(--vp-c-brand-1); }

@container (max-width: 559px) {
  .cv-ring { display: none; }
  .cv-tagline { text-align: left; }
  .cv-list { display: block; }
}
</style>

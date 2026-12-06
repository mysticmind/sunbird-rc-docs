<script setup lang="ts">
// A demo walkthrough as screenshots the reader steps through, one per step; nothing plays on its own.
// Usage in Markdown:
//   <DemoSteps name="education-1-wallet-setup" :steps="3" label="Education demo, part 1"
//     video="/media/education-1-wallet-setup.mp4" cues="0,4,12" />
// Screenshots: public/media/steps/<name>-1.webp, -2.webp, ... All load with the page (they are small), so
// stepping never waits for one and the page doesn't shift. With video, "Watch as a video" plays it in place
// of the screenshot; cues (the second each step starts at) keep the steps and the video in step: the
// highlighted bullet follows the video, and choosing a step jumps the video there.
//
// Each step is tied to the bullet with the same position in the tabs beside it (in a column layout) or
// right after it: the current step's bullet is highlighted and numbered, and clicking a bullet shows its
// step. Every language tab needs one bullet per step, in the same order.
import { withBase } from 'vitepress'
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps<{ name: string; steps: number; label: string; video?: string; cues?: string }>()

const root = ref<HTMLElement>()
const active = ref(0)
const alt = ref('')
const watching = ref(false)
const player = ref<HTMLVideoElement>()
const frameBox = ref<{ width: number; height: number } | null>(null)
const starts = computed(() => (props.cues ?? '').split(',').map((s) => s.trim()).filter(Boolean).map(Number))
const images = computed(() => Array.from({ length: props.steps }, (_, i) => withBase(`/media/steps/${props.name}-${i + 1}.webp`)))

let scope: Element | null = null
let observer: MutationObserver | undefined

// The tabs whose bullets describe the steps: the other column of the same row, or the next block.
function findScope(): Element | null {
  const el = root.value
  if (!el) return null
  const row = el.closest('.rc-columns')
  if (row) return row
  const next = (el.closest('p') ?? el).nextElementSibling
  return next?.classList.contains('plugin-tabs') ? next : null
}
function bullets(): HTMLLIElement[] {
  return scope ? Array.from(scope.querySelectorAll<HTMLLIElement>('.plugin-tabs--content > ul > li')) : []
}
function highlight() {
  const items = bullets()
  items.forEach((li, i) => {
    li.classList.toggle('rc-step-active', i === active.value)
    li.dataset.step = String(i + 1)
  })
  // The screenshot's text alternative is its step's bullet, in the language being read.
  alt.value = items[active.value]?.textContent?.trim() || `${props.label}, step ${active.value + 1}`
}
function go(i: number) {
  active.value = (i + props.steps) % props.steps
  highlight()
  const v = player.value
  if (watching.value && v && starts.value[active.value] !== undefined) {
    v.currentTime = starts.value[active.value]
    v.play().catch(() => {})
  }
}
// While the video plays, the step (and its bullet) follows it.
function onTime() {
  const v = player.value
  if (!v || !starts.value.length) return
  let i = 0
  starts.value.forEach((s, k) => { if (v.currentTime >= s) i = k })
  if (i !== active.value) { active.value = i; highlight() }
}
function toggleVideo() {
  // Keep the frame the size of the screenshot, so the page doesn't move when the video replaces it.
  const img = root.value?.querySelector<HTMLImageElement>('.demo-steps-img:not([hidden])')
  if (!watching.value && img) frameBox.value = { width: img.offsetWidth, height: img.offsetHeight }
  watching.value = !watching.value
  if (watching.value) {
    nextTick(() => {
      const v = player.value
      if (!v) return
      if (starts.value[active.value]) v.currentTime = starts.value[active.value]
      v.play().catch(() => {})
    })
  }
}
function onScopeClick(e: Event) {
  const target = e.target as Element
  const li = target.closest?.('li')
  if (!li || target.closest('a')) return
  const i = bullets().indexOf(li as HTMLLIElement)
  if (i >= 0 && i < props.steps) go(i)
}
function onKey(e: KeyboardEvent) {
  if (e.key === 'ArrowRight') { go(active.value + 1); e.preventDefault() }
  if (e.key === 'ArrowLeft') { go(active.value - 1); e.preventDefault() }
}

onMounted(() => {
  scope = findScope()
  if (scope) {
    scope.classList.add('rc-stepped')
    scope.addEventListener('click', onScopeClick)
    // Only the selected tab's panel exists, so mark the bullets again when another tab is chosen.
    observer = new MutationObserver(() => {
      observer?.disconnect()
      highlight()
      observer?.observe(scope!, { childList: true, subtree: true })
    })
    observer.observe(scope, { childList: true, subtree: true })
  }
  highlight()
})
onBeforeUnmount(() => {
  observer?.disconnect()
  scope?.removeEventListener('click', onScopeClick)
})
</script>

<template>
  <figure ref="root" class="demo-steps" :aria-label="label" @keydown="onKey">
    <div class="demo-steps-frame">
      <video
        v-if="watching && video"
        ref="player"
        class="demo-steps-img demo-steps-player"
        :style="frameBox ? { width: `${frameBox.width}px`, height: `${frameBox.height}px` } : undefined"
        :src="withBase(video)"
        :aria-label="label"
        controls
        muted
        playsinline
        @timeupdate="onTime"
        @seeked="onTime"
      />
      <img
        v-for="(src, i) in images"
        :key="src"
        :src="src"
        :alt="i === active ? alt : ''"
        :hidden="watching || i !== active"
        class="demo-steps-img"
      />
    </div>
    <div class="demo-steps-nav" role="group" :aria-label="`${label} steps`">
      <button type="button" class="demo-steps-arrow" aria-label="Previous step" title="Previous step" @click="go(active - 1)">&#8249;</button>
      <button
        v-for="i in steps"
        :key="i"
        type="button"
        class="demo-steps-dot"
        :class="{ active: i - 1 === active }"
        :aria-label="`Step ${i}`"
        :aria-current="i - 1 === active ? 'step' : undefined"
        @click="go(i - 1)"
      >{{ i }}</button>
      <button type="button" class="demo-steps-arrow" aria-label="Next step" title="Next step" @click="go(active + 1)">&#8250;</button>
    </div>
    <figcaption v-if="video" class="demo-steps-video">
      <button type="button" class="demo-steps-toggle" @click="toggleVideo">{{ watching ? 'Back to steps' : 'Watch as a video' }}</button>
    </figcaption>
  </figure>
</template>

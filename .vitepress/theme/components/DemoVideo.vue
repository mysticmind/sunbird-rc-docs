<script setup lang="ts">
// A demo screen recording. GitBook's animated GIFs are converted to MP4s that play like a GIF (autoplay,
// muted, looping); pass controls for an ordinary video instead. The theme pauses them for reduced motion.
// Usage in Markdown: <DemoVideo src="/media/demo.mp4" label="Education demo, part 1" />
import { withBase } from 'vitepress'
defineProps<{ src: string; label?: string; controls?: boolean }>()
</script>

<template>
  <video v-if="controls" class="video-file" controls preload="metadata" :src="withBase(src)" :aria-label="label" />
  <video v-else class="gif-video" autoplay muted loop playsinline preload="auto" :src="withBase(src)" :aria-label="label" />
</template>

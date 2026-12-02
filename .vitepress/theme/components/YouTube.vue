<script setup lang="ts">
// A YouTube video, from GitBook's embed block. Uses youtube-nocookie.com, which sets no cookies until it plays.
// Usage in Markdown: <YouTube id="HsQK5uSUnDk" title="What is Sunbird RC?" />
defineProps<{ id: string; title?: string }>()
</script>

<template>
  <div class="video-embed">
    <iframe :src="`https://www.youtube-nocookie.com/embed/${id}`" :title="title || 'Video'" allowfullscreen loading="lazy" />
  </div>
</template>

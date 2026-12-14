import { h, nextTick, onMounted, watch } from 'vue'
import DefaultTheme from 'vitepress/theme'
import { useRoute, withBase, type Theme } from 'vitepress'
import mediumZoom from 'medium-zoom'
import { enhanceAppWithTabs } from 'vitepress-plugin-tabs/client'
import ApiOperation from './components/ApiOperation.vue'
import ApiVersion from './components/ApiVersion.vue'
import Mermaid from './components/Mermaid.vue'
import CornerBadges from './components/CornerBadges.vue'
import Announcements from './components/Announcements.vue'
import CoreCapabilities from './components/CoreCapabilities.vue'
import WorkflowDiagram from './components/WorkflowDiagram.vue'
import PossibilitiesDiagram from './components/PossibilitiesDiagram.vue'
import RegistryEvolution from './components/RegistryEvolution.vue'
import VcBenefits from './components/VcBenefits.vue'
import CoreVerbs from './components/CoreVerbs.vue'
import VcUseCases from './components/VcUseCases.vue'
import YouTube from './components/YouTube.vue'
import DemoVideo from './components/DemoVideo.vue'
import DemoSteps from './components/DemoSteps.vue'
import NewsletterBox from './components/NewsletterBox.vue'
import DiagramKey from './components/DiagramKey.vue'
import CopyOrDownloadAsMarkdownButtons from 'vitepress-plugin-llms/vitepress-components/CopyOrDownloadAsMarkdownButtons.vue'
import './custom.css'

// Demo screen recordings play like GIFs. For visitors who ask for reduced motion,
// keep them paused on the first frame and show controls so they can play them on demand.
function respectReducedMotion() {
  if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  document.querySelectorAll<HTMLVideoElement>('video.gif-video').forEach((v) => {
    v.autoplay = false
    v.pause()
    v.controls = true
  })
}

// VitePress does not scroll the sidebar to the current page. After each navigation, if the active
// entry is outside the visible part of the sidebar, scroll the sidebar (only) so it sits near the top third.
function revealActiveSidebarItem(behavior: ScrollBehavior = 'smooth') {
  requestAnimationFrame(() => requestAnimationFrame(() => {
    const sidebar = document.querySelector<HTMLElement>('.VPSidebar')
    const item = sidebar?.querySelector<HTMLElement>('.VPSidebarItem.is-active > .item')
    if (!sidebar || !item) return
    const box = sidebar.getBoundingClientRect()
    const top = parseFloat(getComputedStyle(sidebar).paddingTop) || 0
    const r = item.getBoundingClientRect()
    if (r.top < box.top + top || r.bottom > box.bottom) {
      sidebar.scrollTo({ top: sidebar.scrollTop + (r.top - box.top) - box.height / 3, behavior })
    }
  }))
}

// Click any image in the docs to view it full screen (logos, icons and badges are outside .vp-doc)
const ZOOMABLE = '.vp-doc img:not(a img)'
let zoom: ReturnType<typeof mediumZoom> | undefined
let observer: MutationObserver | undefined
function enableImageZoom() {
  zoom?.detach()
  zoom = mediumZoom(ZOOMABLE, { margin: 24, background: 'rgba(0, 0, 0, 0.8)' })
  // Tabs and other components add images after the page loads (a tab's panel is created when it
  // is selected), so attach those too. medium-zoom skips images it already has.
  if (!observer) {
    let queued = false
    observer = new MutationObserver(() => {
      if (queued) return
      queued = true
      requestAnimationFrame(() => { queued = false; zoom?.attach(ZOOMABLE) })
    })
    observer.observe(document.body, { childList: true, subtree: true })
  }
}

export default {
  extends: DefaultTheme,
  // Digital Public Good badge in the bottom-right corner of every page
  // The home page hero logo links to the Overview, like the main call to action
  Layout: () => h(DefaultTheme.Layout, null, {
    // Announcements below the header on the home page (set in config.mts)
    'layout-top': () => h(Announcements),
    'layout-bottom': () => h(CornerBadges),
    'home-hero-image': () => h('a', { class: 'rc-hero-link', href: withBase('/learn/overview'), 'aria-label': 'Sunbird RC overview' },
      [h('img', { class: 'VPImage image-src', src: withBase('/sunbird-logo.svg'), alt: 'Sunbird' })]),
  }),
  enhanceApp({ app }) {
    enhanceAppWithTabs(app)
    app.component('ApiOperation', ApiOperation)
    app.component('ApiVersion', ApiVersion)
    app.component('Mermaid', Mermaid)
    app.component('CoreCapabilities', CoreCapabilities)
    app.component('WorkflowDiagram', WorkflowDiagram)
    app.component('PossibilitiesDiagram', PossibilitiesDiagram)
    app.component('RegistryEvolution', RegistryEvolution)
    app.component('VcBenefits', VcBenefits)
    app.component('CoreVerbs', CoreVerbs)
    app.component('VcUseCases', VcUseCases)
    app.component('YouTube', YouTube)
    app.component('DemoVideo', DemoVideo)
    app.component('DemoSteps', DemoSteps)
    app.component('NewsletterBox', NewsletterBox)
    app.component('DiagramKey', DiagramKey)
    app.component('CopyOrDownloadAsMarkdownButtons', CopyOrDownloadAsMarkdownButtons)
  },
  setup() {
    const route = useRoute()
    onMounted(() => { respectReducedMotion(); revealActiveSidebarItem('instant'); enableImageZoom() })
    watch(() => route.path, () => nextTick(() => { respectReducedMotion(); revealActiveSidebarItem(); enableImageZoom() }))
  },
} satisfies Theme

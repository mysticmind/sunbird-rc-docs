<script setup lang="ts">
// The Sunbird RC flow, from a trusted record to a verified credential, as four columns that match the steps on
// learn/how-it-works.md: Registry (optional), Credentials, Holder and Verifier, joined by labelled arrows.
// Registry and Credentials are Sunbird RC (solid headers); the holder's wallet and the verifier are outside it
// (outlined headers).
import { icon } from './icons'

const svg = (name: string, size = 18) => icon(name, size)
</script>

<template>
  <div class="wf-wrap">
    <div class="wf" role="img" aria-label="Sunbird RC workflow, in four steps. Registry and Credentials each work on their own, or together. 1, Registry: users are onboarded by self-registration, invitation or an existing registry, and records can be attested. 2, Credentials: a record from the Registry, or from your own system through the API, is issued as a signed verifiable credential. 3, Holder: the credential goes to a wallet or eLocker, by OpenID4VCI or download. 4, Verifier: the holder presents it by QR code or OpenID4VP, and the verifier checks its signature and status.">
      <!-- 1. Registry -->
      <section class="wf-col">
        <p class="wf-head"><span class="wf-num">1</span>Registry</p>
        <div class="wf-panel">
          <div class="wf-node"><span class="wf-icon" v-html="svg('userPlus')" /><span>Onboard users<small>Self-registration, invitation or an existing registry</small></span></div>
          <div class="wf-step"><span class="wf-arrow" v-html="svg('arrowDown', 16)" /></div>
          <div class="wf-node"><span class="wf-icon" v-html="svg('clipboardCheck')" /><span>Attest records<small>Optional</small></span></div>
        </div>
      </section>

      <div class="wf-gutter">
        <span class="wf-tag">Record</span>
        <span class="wf-arrow wf-arrow-x" v-html="svg('arrowRight', 20)" />
      </div>

      <!-- 2. Credentials -->
      <section class="wf-col">
        <p class="wf-head"><span class="wf-num">2</span>Credentials</p>
        <div class="wf-panel">
          <div class="wf-node"><span class="wf-icon" v-html="svg('database')" /><span>Or your own system<small>Through the API</small></span></div>
          <div class="wf-step"><span class="wf-arrow" v-html="svg('arrowDown', 16)" /></div>
          <div class="wf-node wf-key"><span class="wf-icon" v-html="svg('award')" /><span>Issue a signed VC<small><span class="wf-nowrap">JSON-LD</span>, JWT or <span class="wf-nowrap">SD-JWT</span></small></span></div>
        </div>
      </section>

      <div class="wf-gutter">
        <span class="wf-tag">Offer or download</span>
        <span class="wf-arrow wf-arrow-x" v-html="svg('arrowRight', 20)" />
      </div>

      <!-- 3. Holder -->
      <section class="wf-col">
        <p class="wf-head wf-head-out"><span class="wf-num">3</span>Holder</p>
        <div class="wf-panel">
          <div class="wf-node"><span class="wf-icon" v-html="svg('wallet')" /><span>Wallet or eLocker<small>Receives the VC by OpenID4VCI, or as a download</small></span></div>
        </div>
      </section>

      <div class="wf-gutter">
        <span class="wf-tag">Present</span>
        <span class="wf-arrow wf-arrow-x" v-html="svg('arrowRight', 20)" />
      </div>

      <!-- 4. Verifier -->
      <section class="wf-col">
        <p class="wf-head wf-head-out"><span class="wf-num">4</span>Verifier</p>
        <div class="wf-panel">
          <div class="wf-node"><span class="wf-icon" v-html="svg('scan')" /><span>Scan or request<small>QR code, or OpenID4VP</small></span></div>
          <div class="wf-step"><span class="wf-arrow" v-html="svg('arrowDown', 16)" /></div>
          <div class="wf-node"><span class="wf-icon" v-html="svg('circleCheck')" /><span>Verify<small>Signature and status</small></span></div>
        </div>
      </section>
    </div>
    <p class="wf-note"><span class="wf-swatch" /> Sunbird RC: Registry and Credentials each work on their own, or together <span class="wf-swatch wf-swatch-out" /> Outside Sunbird RC</p>
  </div>
</template>

<style scoped>
.wf-wrap { container-type: inline-size; margin: 24px 0 8px; }
.wf {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 56px minmax(0, 1fr) 56px minmax(0, 1fr) 56px minmax(0, 1fr);
  align-items: stretch;
}

/* .vp-doc gives every <p> a margin and a 28px line height; reset it here */
.wf p { margin: 0; line-height: 1.4; }

.wf-col { display: flex; flex-direction: column; gap: 10px; min-width: 0; }

/* Solid header band, matching the Core Capabilities diagram: white text on rust, 5.7:1 */
.wf-head {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 48px;
  padding: 8px 10px;
  border: 1.5px solid #a84a2a;
  border-radius: 10px;
  background: #a84a2a;
  color: #fff;
  font-size: 14.5px;
  font-weight: 600;
  text-align: center;
}
.wf-head small { display: block; font-size: 11.5px; font-weight: 500; line-height: 1.2; }
/* Outside Sunbird RC: the same band, outlined */
.wf-head-out { background: transparent; color: var(--vp-c-text-1); }
.dark .wf-head-out { border-color: var(--vp-c-brand-1); }
.wf-num {
  display: grid;
  place-items: center;
  flex: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #fff;
  color: #a84a2a;
  font-size: 12px;
  font-weight: 700;
}
.wf-head-out .wf-num { background: #a84a2a; color: #fff; }

.wf-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 16px 6px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 10px;
  background: var(--vp-c-bg);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}

/* One step: an icon in a brand-coloured ring with its label underneath */
.wf-node {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  text-align: center;
  font-size: 13.5px;
  font-weight: 500;
  line-height: 1.3;
  color: var(--vp-c-text-1);
}
.wf-node small { display: block; margin-top: 2px; font-size: 12px; font-weight: 400; color: var(--vp-c-text-2); }
.wf-icon {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border: 1.5px solid currentColor;
  border-radius: 50%;
  color: var(--vp-c-brand-1);
}
/* The outcome of issuance, filled so it stands out: white icon on the brand orange (4.4:1 light) */
.wf-key .wf-icon { background: var(--vp-c-brand-1); border-color: var(--vp-c-brand-1); color: #fff; }
.dark .wf-key .wf-icon { color: #1b1b1f; }
.wf-icon :deep(svg), .wf-arrow :deep(svg) { display: block; }

.wf-step { display: flex; align-items: center; gap: 6px; }
.wf-arrow { color: var(--vp-c-text-3); }
.wf-nowrap { white-space: nowrap; }

/* Labelled arrow between columns */
.wf-gutter {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 58px 0 0; /* clear the header bands, so the arrow points at the panels */
}
.wf-tag {
  font-size: 11.5px;
  font-weight: 500;
  line-height: 1.3;
  text-align: center;
  color: var(--vp-c-text-2);
}
.wf-arrow-x { color: var(--vp-c-text-2); }

/* Key: which columns are Sunbird RC */
.wf-wrap .wf-note {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin: 12px 0 0;
  font-size: 12.5px;
  line-height: 1.4;
  color: var(--vp-c-text-2);
}
.wf-swatch { width: 14px; height: 10px; border: 1.5px solid #a84a2a; border-radius: 3px; background: #a84a2a; }
.wf-swatch-out { margin-left: 10px; background: transparent; }

/* Wide screens, where the page outline sits on the right: let the diagram reach a little past the text column on
   both sides, into the empty margins, so the four columns have more room */
@media (min-width: 1280px) {
  .wf-wrap { margin-inline: -32px; }
}
@media (min-width: 1440px) {
  .wf-wrap { margin-inline: -64px; }
}

/* Narrow spaces (phones, or a narrow text column): the columns stack and the arrows point down */
@container (max-width: 639px) {
  .wf { grid-template-columns: minmax(0, 1fr); }
  .wf-gutter { flex-direction: row-reverse; justify-content: center; gap: 8px; padding: 10px 0; }
  .wf-arrow-x { transform: rotate(90deg); }
}
</style>

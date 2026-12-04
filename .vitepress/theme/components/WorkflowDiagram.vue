<script setup lang="ts">
// The Sunbird RC flow, from a registry record to a verified credential, drawn like the original slide:
// three columns (Registry, Credential issuance, Verification and wallets) joined by labelled arrows.
// Same steps and labels as the slide it replaces on learn/how-it-works.md.
import { icon } from './icons'

const svg = (name: string, size = 18) => icon(name, size)
</script>

<template>
  <div class="wf-wrap">
    <div class="wf" role="img" aria-label="Sunbird RC workflow. Registry: an existing registry such as an HRMS or internal portal is registrified, and users are onboarded. Via API or link, records go to credential issuance: build a VC, or send a claim; both are reviewed and attested, then the VC is issued. The VC is presented to an accepting party, who scans and verifies it, or the holder accesses it via an eLocker or wallet.">
      <!-- Registry -->
      <section class="wf-col">
        <p class="wf-head">Registry</p>
        <div class="wf-panel">
          <div class="wf-node"><span class="wf-icon" v-html="svg('userPlus')" /><span>User onboard</span></div>
          <div class="wf-step"><span class="wf-arrow" v-html="svg('arrowUp', 16)" /><span class="wf-tag">Registrify</span></div>
          <div class="wf-node"><span class="wf-icon" v-html="svg('database')" /><span>Existing registry<small>HRMS / internal portal</small></span></div>
        </div>
      </section>

      <div class="wf-gutter">
        <span class="wf-tag">Via API / link</span>
        <span class="wf-arrow wf-arrow-x" v-html="svg('arrowRight', 20)" />
      </div>

      <!-- Credential issuance -->
      <section class="wf-col">
        <p class="wf-head">Credential issuance</p>
        <div class="wf-panel">
          <div class="wf-pair">
            <div class="wf-node"><span class="wf-icon" v-html="svg('fileText')" /><span>Build VC</span></div>
            <div class="wf-node"><span class="wf-icon" v-html="svg('send')" /><span>Send claim</span></div>
          </div>
          <div class="wf-step"><span class="wf-arrow" v-html="svg('arrowDown', 16)" /></div>
          <div class="wf-node"><span class="wf-icon" v-html="svg('clipboardCheck')" /><span>Review and attest</span></div>
          <div class="wf-step"><span class="wf-arrow" v-html="svg('arrowDown', 16)" /></div>
          <div class="wf-node wf-key"><span class="wf-icon" v-html="svg('award')" /><span>Issue VC</span></div>
        </div>
      </section>

      <div class="wf-gutter">
        <span class="wf-tag">Present VC to accepting party</span>
        <span class="wf-arrow wf-arrow-x" v-html="svg('arrowRight', 20)" />
      </div>

      <!-- Verification and wallets -->
      <section class="wf-col">
        <p class="wf-head">Verification and wallets</p>
        <div class="wf-panel wf-panel-split">
          <div class="wf-pair wf-pair-arrow">
            <div class="wf-node"><span class="wf-icon" v-html="svg('scan')" /><span>Scan</span></div>
            <span class="wf-arrow" v-html="svg('arrowRight', 16)" />
            <div class="wf-node"><span class="wf-icon" v-html="svg('circleCheck')" /><span>Verify</span></div>
          </div>
        </div>
        <div class="wf-panel wf-panel-split">
          <div class="wf-node"><span class="wf-icon" v-html="svg('wallet')" /><span>Access via eLockers / wallet</span></div>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.wf-wrap { container-type: inline-size; margin: 24px 0 8px; }
.wf {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 64px minmax(0, 1fr) 64px minmax(0, 1fr);
  align-items: stretch;
}

/* .vp-doc gives every <p> a margin and a 28px line height; reset it here */
.wf p { margin: 0; line-height: 1.4; }

.wf-col { display: flex; flex-direction: column; gap: 10px; min-width: 0; }

/* Solid header band, matching the Core Capabilities diagram: white text on rust, 5.7:1 */
.wf-head {
  padding: 10px 12px;
  border-radius: 10px;
  background: #a84a2a;
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  text-align: center;
}

.wf-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 16px 10px;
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

.wf-pair { display: flex; justify-content: center; align-items: flex-start; gap: 14px; }
.wf-pair-arrow { align-items: center; gap: 8px; }
.wf-pair-arrow .wf-arrow { margin-top: -18px; } /* line up with the icons, not the labels */

.wf-step { display: flex; align-items: center; gap: 6px; }
.wf-arrow { color: var(--vp-c-text-3); }

/* Labelled arrow between columns */
.wf-gutter {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 44px 4px 0; /* clear the header bands, so the arrow points at the panels */
}
.wf-tag {
  font-size: 11.5px;
  font-weight: 500;
  line-height: 1.3;
  text-align: center;
  color: var(--vp-c-text-2);
}
.wf-arrow-x { color: var(--vp-c-text-2); }

/* Narrow spaces (phones, or a narrow text column): the columns stack and the arrows point down */
@container (max-width: 599px) {
  .wf { grid-template-columns: minmax(0, 1fr); }
  .wf-gutter { flex-direction: row-reverse; justify-content: center; gap: 8px; padding: 10px 0; }
  .wf-arrow-x { transform: rotate(90deg); }
}
</style>

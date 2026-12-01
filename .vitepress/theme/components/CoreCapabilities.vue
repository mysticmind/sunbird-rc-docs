<script setup lang="ts">
// Core capabilities at a glance, in three columns like the original Sunbird RC slide it replaces.
// Keep it in step with the capability matrix on learn/core-capabilities.md: same capabilities, same statuses.
import { icon } from './icons'

type Status = 'Opt-in' | 'In development'
interface Capability { title: string; text: string; icon: string; status?: Status }
interface Column { name: string; items: Capability[] }

const columns: Column[] = [
  {
    name: 'Registry',
    items: [
      { icon: 'database', title: 'Single source of truth', text: 'Schemas with field types and field-level privacy' },
      { icon: 'userPlus', title: 'Onboarding and access', text: 'Bulk CSV, self-registration, login and authorization' },
      { icon: 'search', title: 'Discovery', text: 'Public, private or consent-based visibility' },
      { icon: 'clipboardCheck', title: 'Attestation and claims', text: 'Multi-level workflows, manual or automatic' },
      { icon: 'userCheck', title: 'Consent', text: 'Grant, revoke and audit access' },
      { icon: 'chart', title: 'Analytics', text: 'Basic analytics for registries' },
    ],
  },
  {
    name: 'Credential issuance',
    items: [
      { icon: 'award', title: 'Issuance services', text: 'Issue, update and revoke W3C verifiable credentials' },
      { icon: 'layers', title: 'Credential formats', text: 'ldp_vc, jwt_vc_json, vc+sd-jwt and mso_mdoc' },
      { icon: 'link', title: 'From registry records', text: 'A registry issues credentials from its own data' },
      { icon: 'landmark', title: 'Authority Service', text: 'Multi-tenant access control and record review', status: 'In development' },
    ],
  },
  {
    name: 'Verification and wallets',
    items: [
      { icon: 'shieldCheck', title: 'Verification', text: "Anyone can check a credential's signature and status" },
      { icon: 'wallet', title: 'Wallet issuance', text: 'OpenID4VCI: any compliant wallet can fetch credentials', status: 'Opt-in' },
      { icon: 'share', title: 'Wallet presentation', text: 'OpenID4VP: the holder chooses what to share', status: 'Opt-in' },
    ],
  },
]

const svg = (name: string) => icon(name, 16)
</script>

<template>
  <div class="cc-wrap">
    <div class="cc">
      <section v-for="col in columns" :key="col.name" class="cc-col" :aria-label="col.name">
        <p class="cc-head">{{ col.name }}</p>
        <ul>
          <li v-for="c in col.items" :key="c.title">
            <span class="cc-icon" v-html="svg(c.icon)" />
            <div>
              <p class="cc-title">{{ c.title }}<span v-if="c.status" class="cc-status" :class="c.status === 'Opt-in' ? 'opt-in' : 'in-dev'">{{ c.status }}</span></p>
              <p class="cc-text">{{ c.text }}</p>
            </div>
          </li>
        </ul>
      </section>
    </div>
  </div>
  <p class="cc-note">All released, except where marked. Opt-in features come with the OID4VC service, which is enabled separately.</p>
</template>

<style scoped>
.cc-wrap { container-type: inline-size; }
.cc {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin: 24px 0 0;
}

/* .vp-doc gives every <p>, <ul> and <li> margins and a 28px line height; reset them here */
.cc p, .cc-note { margin: 0; line-height: 1.4; }
.cc ul { margin: 0; padding: 0; list-style: none; }
.cc li { margin: 0; }

/* Solid header band, as on the original slide: white text on rust, 5.7:1 */
.cc-head {
  padding: 10px 14px;
  border-radius: 10px 10px 0 0;
  background: #a84a2a;
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  text-align: center;
}

/* Each column is a box joined to its header band, like the panels in the Workflow and Possibilities diagrams */
.cc-col {
  display: flex;
  flex-direction: column;
  border: 1px solid var(--vp-c-divider);
  border-radius: 10px;
  background: var(--vp-c-bg);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}
.cc-head { margin: -1px -1px 0 !important; } /* cover the box's top border */
.cc-col ul { flex: 1; padding: 6px 16px 18px !important; }

/* Icon beside the title, description underneath at the full width of the box, so it doesn't wrap into a thin strip */
.cc li {
  padding: 14px 0 0;
  display: grid;
  grid-template-columns: 32px minmax(0, 1fr);
  column-gap: 10px;
  row-gap: 4px;
  align-items: center;
}
.cc li > div { display: contents; }
.cc-text { grid-column: 1 / -1; }

/* Icon in a thin brand-coloured ring */
.cc-icon {
  flex: none;
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border: 1.5px solid currentColor;
  border-radius: 50%;
  color: var(--vp-c-brand-1);
}
.cc-icon :deep(svg) { display: block; }

.cc-title { font-size: 15px; font-weight: 600; color: var(--vp-c-text-1); overflow-wrap: normal; word-break: normal; }
.cc-text { margin-top: 0 !important; font-size: 14px; color: var(--vp-c-text-2); }

/* Status tag after the title; it moves to the next line as a whole when the title is long.
   Text is 5.6:1 or better on the tag's fill in both themes. */
.cc-status {
  display: inline-block;
  margin-left: 6px;
  padding: 0 6px;
  border-radius: 4px;
  font-size: 11.5px;
  font-weight: 600;
  line-height: 1.6;
  vertical-align: 2px;
  white-space: nowrap;
}
.cc-status.opt-in { color: #4a4fb5; background: #eef0ff; }
.cc-status.in-dev { color: #8a5300; background: #fdf0d5; }
.dark .cc-status.opt-in { color: #c3c6ff; background: #2e3360; }
.dark .cc-status.in-dev { color: #f8cf7e; background: #4a3714; }

.cc-note { margin: 18px 0 8px !important; font-size: 13px; color: var(--vp-c-text-2); }

/* Sized by the space the diagram has, not the screen: three columns down to about 600px,
   then Registry across the top with the two credential columns side by side, then one column. */
@container (max-width: 599px) {
  .cc { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .cc-col:first-child { grid-column: 1 / -1; }
  .cc-col:first-child ul { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 16px; }
}
@container (max-width: 439px) {
  .cc, .cc-col:first-child ul { grid-template-columns: minmax(0, 1fr); }
}
</style>

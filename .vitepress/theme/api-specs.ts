// The OpenAPI specs in /openapi, each with its overlay (openapi/overlays/<spec>.yaml) merged in by openapi-merge.js.
// Shared by ApiOperation.vue and ApiVersion.vue, so both show the same thing.
import yaml from 'js-yaml'
import { buildSpec } from './openapi-merge.js'

const raw = import.meta.glob('../../openapi/*.yaml', { query: '?raw', import: 'default', eager: true }) as Record<string, string>
const overlays = import.meta.glob('../../openapi/overlays/*.yaml', { query: '?raw', import: 'default', eager: true }) as Record<string, string>
const name = (file: string) => file.split('/').pop()!.replace(/\.yaml$/, '')
const overlayByName = Object.fromEntries(Object.entries(overlays).map(([f, t]) => [name(f), yaml.load(t)]))

export const specs: Record<string, any> = {}
for (const [file, text] of Object.entries(raw)) specs[name(file)] = buildSpec(yaml.load(text), overlayByName[name(file)])

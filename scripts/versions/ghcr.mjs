// Shared by scripts/versions/check.mjs and scripts/versions/new-release.mjs.

// The tags of ghcr.io/sunbird-rc/<image>, or null when there is no such image
export async function tags(image) {
  const token = (await (await fetch(`https://ghcr.io/token?scope=repository:sunbird-rc/${image}:pull`)).json()).token
  const res = await fetch(`https://ghcr.io/v2/sunbird-rc/${image}/tags/list?n=1000`, { headers: { Authorization: `Bearer ${token}` } })
  if (!res.ok) return null
  return (await res.json()).tags ?? []
}

// A GitHub API request to Sunbird-RC/sunbird-rc-core (raw.githubusercontent.com is blocked on some networks).
// GITHUB_TOKEN raises the rate limit.
export async function github(path, accept = 'application/vnd.github+json') {
  const headers = { Accept: accept }
  if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`
  return fetch(`https://api.github.com/repos/Sunbird-RC/sunbird-rc-core/${path}`, { headers })
}

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function search(query, topK = 5) {
  const res = await fetch(`${BASE}/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, top_k: topK }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `Request failed: ${res.status}`)
  }
  return res.json()
}

export async function triggerIndex() {
  const res = await fetch(`${BASE}/index`, { method: 'POST' })
  if (!res.ok) throw new Error(`Index trigger failed: ${res.status}`)
  return res.json()
}

export async function getIndexStatus() {
  const res = await fetch(`${BASE}/index/status`)
  if (!res.ok) throw new Error(`Status fetch failed: ${res.status}`)
  return res.json()
}

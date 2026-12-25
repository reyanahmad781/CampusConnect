export async function api(path, { method = 'GET', body, blob } = {}) {
  const headers = {}
  const token = localStorage.getItem('token')
  if (token) headers.Authorization = `Bearer ${token}`
  if (body && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(body)
  }
  const res = await fetch('/api' + path, { method, headers, body })
  if (!res.ok) {
    const { detail } = await res.json().catch(() => ({}))
    const message = Array.isArray(detail)
      ? detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join(', ')
      : detail || 'Request failed. Check that the backend is running.'
    throw Object.assign(new Error(message), { status: res.status })
  }
  return blob ? res.blob() : res.json()
}

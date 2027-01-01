
const API_BASE_URL = 'http://127.0.0.1:5001'

export async function api(url, options = {}) {
  const response = await fetch(`${API_BASE_URL}${url}`, options)

  let data
  try {
    data = await response.json()
  } catch {
    data = null
  }

  if (!response.ok) {
    throw new Error(data?.error || `Request failed: ${response.status}`)
  }

  return data
}

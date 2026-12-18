// The only file that calls fetch. Every view imports from here.
// URLs are relative (/api/v1/...), so the same code works with the Vite
// proxy on the laptop and with Nginx on VM1.
// The login token is in an HttpOnly cookie, so JavaScript never sees it.

// Thrown for every failure. code is the HTTP status from the backend.
export class ApiError extends Error {
  constructor(code, message) {
    super(message)
    this.code = code
  }
}

// path is written WITHOUT /api/v1, for example "/sites/3". Returns "data".
export async function api(method, path, body) {
  const options = { method: method, credentials: 'same-origin' }
  if (body) {
    options.headers = { 'Content-Type': 'application/json' }
    options.body = JSON.stringify(body)
  }

  let json
  try {
    const response = await fetch('/api/v1' + path, options)
    json = await response.json()
  } catch (error) {
    // no network, or a reply that is not JSON (for example Nginx 502)
    throw new ApiError(502, 'Backend not reachable')
  }

  if (!json.ok) {
    throw new ApiError(json.error.code, json.error.message)
  }
  return json.data
}

export const apiGet = (path) => api('GET', path)
export const apiPost = (path, body) => api('POST', path, body)
export const apiPatch = (path, body) => api('PATCH', path, body)
export const apiDelete = (path) => api('DELETE', path)

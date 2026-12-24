// Who is logged in. Views read session.user.
import { reactive } from 'vue'
import { apiGet, apiPost } from './api.js'

// user = { id, email, role } or null
export const session = reactive({ user: null, checked: false })

export async function loadMe() {
  try {
    session.user = await apiGet('/auth/me')
  } catch (error) {
    session.user = null
  }
  session.checked = true
}

export async function login(email, password) {
  await apiPost('/auth/login', { email: email, password: password })
  await loadMe()
}

export async function logout() {
  await apiPost('/auth/logout')
  session.user = null
}

import { createRouter, createWebHistory } from 'vue-router'
import { session, loadMe } from './auth.js'

import LoginView from './views/LoginView.vue'
import RegisterView from './views/RegisterView.vue'
import ChangePasswordView from './views/ChangePasswordView.vue'
import SitesView from './views/SitesView.vue'
import SiteFormView from './views/SiteFormView.vue'
import AdminView from './views/AdminView.vue'
import StatusView from './views/StatusView.vue'

// meta.auth = must be logged in, meta.admin = must be an admin.
const routes = [
  { path: '/', redirect: '/sites' },
  { path: '/login', component: LoginView },
  { path: '/register', component: RegisterView },
  { path: '/change-password', component: ChangePasswordView, meta: { auth: true } },
  { path: '/sites', component: SitesView, meta: { auth: true } },
  { path: '/sites/new', component: SiteFormView, meta: { auth: true } },
  { path: '/sites/:id/edit', component: SiteFormView, meta: { auth: true } },
  { path: '/admin', component: AdminView, meta: { auth: true, admin: true } },
  { path: '/status', component: StatusView },
  { path: '/:pathMatch(.*)*', redirect: '/sites' },
]

const router = createRouter({
  history: createWebHistory(),
  routes: routes,
})

// Route guard: runs before every page change.
router.beforeEach(async (to) => {
  if (!session.checked) {
    await loadMe()
  }
  if (to.meta.auth && !session.user) {
    return '/login?next=' + to.path
  }
  if (to.meta.admin && session.user.role !== 'admin') {
    return '/sites'
  }
})

export default router

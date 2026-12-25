<!-- Admin page: every user and every site. Owner: Zoha, Z12 (SRS §5.12, FR-FE-12)
     The router already sends non-admins away (meta.admin); the backend answers 403 to them anyway. -->
<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiGet } from '../api.js'

const router = useRouter()

const users = ref([])
const sites = ref([])
const loading = ref(true)
const error = ref('')

// "2026-12-23T10:00:00.123456+00:00" -> "2026-12-23 10:00"
function shortDate(text) {
  return text.replace('T', ' ').slice(0, 16)
}

onMounted(async () => {
  try {
    // Both lists at the same time
    const [userList, siteList] = await Promise.all([
      apiGet('/admin/users'),
      apiGet('/admin/sites'),
    ])
    users.value = userList
    sites.value = siteList
  } catch (e) {
    if (e.code === 401) {
      router.push('/login?next=/admin')
    } else {
      error.value = e.message   // for example "Admin only" (403)
    }
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div>
    <h2>Admin</h2>

    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="loading">Loading...</p>

    <template v-else-if="!error">
      <h3>All users ({{ users.length }})</h3>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Email</th>
            <th>Role</th>
            <th>Created</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.id }}</td>
            <td>{{ user.email }}</td>
            <td>{{ user.role }}</td>
            <td>{{ shortDate(user.created_at) }}</td>
          </tr>
        </tbody>
      </table>

      <h3>All sites ({{ sites.length }})</h3>
      <p v-if="sites.length === 0">No sites yet.</p>
      <table v-else>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Slug</th>
            <th>Origin URL</th>
            <th>Secret</th>
            <th>Cache</th>
            <th>Rate limit</th>
            <th>Status</th>
            <th>Created</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="site in sites" :key="site.id">
            <td>{{ site.id }}</td>
            <td>{{ site.name }}</td>
            <td>{{ site.slug }}</td>
            <td>{{ site.origin_url }}</td>
            <td>{{ site.origin_secret }}</td>
            <td>{{ site.cache_enabled ? 'on, ' + site.cache_ttl_s + ' s' : 'off' }}</td>
            <td>{{ site.rate_limit_per_min }}/min</td>
            <td>{{ site.status }}</td>
            <td>{{ shortDate(site.created_at) }}</td>
          </tr>
        </tbody>
      </table>
    </template>
  </div>
</template>

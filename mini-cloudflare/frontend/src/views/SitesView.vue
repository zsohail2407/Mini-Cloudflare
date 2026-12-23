<!-- Records list. Owner: Zoha, Z10 (SRS §5.12, FR-FE-10) -->
<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { apiGet, apiDelete } from '../api.js'

const router = useRouter()

const sites = ref([])
const me = ref(null)          // { id, email, role } from /auth/me
const showAll = ref(false)    // admins only: ?all=true
const loading = ref(true)
const error = ref('')

const isAdmin = computed(() => me.value && me.value.role === 'admin')

// Any 401 means the session is gone: go to the login page and come back here after.
function handleError(e) {
  if (e.code === 401) {
    router.push('/login?next=/sites')
  } else {
    error.value = e.message
  }
}

async function loadSites() {
  loading.value = true
  error.value = ''
  try {
    const path = showAll.value ? '/sites?all=true' : '/sites'
    sites.value = await apiGet(path)
  } catch (e) {
    handleError(e)
  } finally {
    loading.value = false
  }
}

async function removeSite(site) {
  if (!confirm('Delete ' + site.name + '?')) return
  error.value = ''
  try {
    await apiDelete('/sites/' + site.id)
    sites.value = sites.value.filter((s) => s.id !== site.id)
  } catch (e) {
    handleError(e)
  }
}

// "2026-12-23T10:00:00Z" -> "2026-12-23 10:00"
function shortDate(text) {
  return text.replace('T', ' ').slice(0, 16)
}

onMounted(async () => {
  try {
    me.value = await apiGet('/auth/me')
  } catch (e) {
    handleError(e)
    return
  }
  await loadSites()
})
</script>

<template>
  <!-- Show nothing until /auth/me answers, so a logged-out user goes straight to
       the login page without a flash of this page. -->
  <div v-if="me">
    <h2>My sites</h2>

    <p>
      <router-link to="/sites/new">Add a site</router-link>
    </p>

    <label v-if="isAdmin" class="inline">
      <input type="checkbox" v-model="showAll" @change="loadSites" />
      Show all users' sites
    </label>

    <p v-if="error" class="error">{{ error }}</p>

    <p v-if="loading">Loading...</p>

    <p v-else-if="sites.length === 0 && !error">No sites yet.</p>

    <table v-else-if="sites.length > 0">
      <thead>
        <tr>
          <th>Name</th>
          <th>Slug</th>
          <th>Origin URL</th>
          <th>Secret</th>
          <th>Cache</th>
          <th>Rate limit</th>
          <th>Status</th>
          <th>Created</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="site in sites" :key="site.id">
          <td>{{ site.name }}</td>
          <td>{{ site.slug }}</td>
          <td>{{ site.origin_url }}</td>
          <td>{{ site.origin_secret }}</td>
          <td>{{ site.cache_enabled ? 'on, ' + site.cache_ttl_s + ' s' : 'off' }}</td>
          <td>{{ site.rate_limit_per_min }}/min</td>
          <td>{{ site.status }}</td>
          <td>{{ shortDate(site.created_at) }}</td>
          <td>
            <router-link :to="'/sites/' + site.id + '/edit'">Edit</router-link>
            <button class="small" @click="removeSite(site)">Delete</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.inline {
  display: flex;
  align-items: center;
  gap: 6px;
}

.inline input {
  width: auto;
}

/* Edit link on top, Delete button under it (the page is only 700px wide) */
.small {
  display: block;
  margin-top: 4px;
  padding: 2px 8px;
}
</style>

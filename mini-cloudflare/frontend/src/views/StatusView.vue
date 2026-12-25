<!-- Status page: /health and /whoami. Owner: Ali, A11 (SRS §5.12, FR-FE-13) -->
<script setup>
import { ref, onMounted } from 'vue'
import { apiGet } from '../api.js'

const health = ref(null)
const whoami = ref(null)
const healthError = ref('')
const whoamiError = ref('')
const loading = ref(false)

// Two separate calls, so if one fails the other still shows.
async function loadHealth() {
  health.value = null
  healthError.value = ''
  try {
    health.value = await apiGet('/health')
  } catch (e) {
    healthError.value = e.message
  }
}

async function loadWhoami() {
  whoami.value = null
  whoamiError.value = ''
  try {
    whoami.value = await apiGet('/whoami')
  } catch (e) {
    whoamiError.value = e.message
  }
}

async function loadAll() {
  loading.value = true
  await Promise.all([loadHealth(), loadWhoami()])
  loading.value = false
}

onMounted(loadAll)
</script>

<template>
  <h2>Status</h2>

  <h3>Backend</h3>
  <p v-if="healthError" class="error">{{ healthError }}</p>
  <table v-else-if="health">
    <tbody>
      <tr><th>Hostname</th><td>{{ health.hostname }}</td></tr>
      <tr><th>IP</th><td>{{ health.ip }}</td></tr>
      <tr>
        <th>Database</th>
        <td :class="health.database ? 'success' : 'error'">
          {{ health.database ? 'connected' : 'not connected' }}
        </td>
      </tr>
    </tbody>
  </table>
  <p v-else>Loading...</p>

  <h3>Who am I</h3>
  <p v-if="whoamiError" class="error">{{ whoamiError }}</p>
  <table v-else-if="whoami">
    <tbody>
      <tr><th>Client IP (seen by the backend)</th><td>{{ whoami.client_ip }}</td></tr>
      <tr><th>Server IP</th><td>{{ whoami.server_ip }}</td></tr>
      <tr><th>Verdict</th><td>{{ whoami.verdict }}</td></tr>
      <tr><th>X-Real-IP</th><td>{{ whoami.x_real_ip || 'none' }}</td></tr>
      <tr><th>X-Forwarded-For</th><td>{{ whoami.x_forwarded_for || 'none' }}</td></tr>
    </tbody>
  </table>
  <p v-else>Loading...</p>

  <button :disabled="loading" @click="loadAll">Refresh</button>
</template>

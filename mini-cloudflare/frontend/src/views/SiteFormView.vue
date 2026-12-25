<!-- Create and edit form for one site. Owner: Zoha, Z11 (SRS §5.12, FR-FE-11)
     /sites/new       create: name, slug, origin URL, secret
     /sites/:id/edit  edit:   name + settings only (the backend rejects slug, URL and secret on PATCH) -->
<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { apiGet, apiPost, apiPatch } from '../api.js'

const route = useRoute()
const router = useRouter()

const siteId = route.params.id           // undefined on /sites/new
const isEdit = computed(() => siteId !== undefined)

// Create fields
const name = ref('')
const slug = ref('')
const originUrl = ref('')
const originSecret = ref('')
// Edit-only settings
const cacheEnabled = ref(true)
const cacheTtl = ref(60)
const rateLimit = ref(100)

const error = ref('')
const loading = ref(false)   // loading the site (edit) or saving
const ready = ref(false)     // the form is shown once the page knows who the user is

function handleError(e) {
  if (e.code === 401) {
    router.push('/login?next=' + encodeURIComponent(route.fullPath))
  } else {
    error.value = e.message   // the server's own text, for example "Invalid input: slug"
  }
}

onMounted(async () => {
  if (!isEdit.value) {
    ready.value = true
    return
  }
  try {
    const site = await apiGet('/sites/' + siteId)
    name.value = site.name
    slug.value = site.slug
    originUrl.value = site.origin_url
    cacheEnabled.value = site.cache_enabled
    cacheTtl.value = site.cache_ttl_s
    rateLimit.value = site.rate_limit_per_min
    ready.value = true
  } catch (e) {
    handleError(e)
  }
})

async function save() {
  error.value = ''
  loading.value = true
  try {
    if (isEdit.value) {
      await apiPatch('/sites/' + siteId, {
        name: name.value,
        cache_enabled: cacheEnabled.value,
        cache_ttl_s: cacheTtl.value,
        rate_limit_per_min: rateLimit.value,
      })
    } else {
      await apiPost('/sites', {
        name: name.value,
        slug: slug.value,
        origin_url: originUrl.value,
        origin_secret: originSecret.value,
      })
    }
    router.push('/sites')
  } catch (e) {
    handleError(e)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div v-if="ready">
    <h2>{{ isEdit ? 'Edit site' : 'Add a site' }}</h2>

    <!-- novalidate: the browser's own checks stay off, so the backend's 400 message is what the user sees -->
    <form novalidate @submit.prevent="save">
      <label>
        Name
        <input v-model="name" type="text" maxlength="80" />
      </label>

      <label>
        Slug
        <input v-model="slug" type="text" :disabled="isEdit" placeholder="my-site (a-z, 0-9, -)" />
      </label>

      <label>
        Origin URL
        <input v-model="originUrl" type="text" :disabled="isEdit" placeholder="https://example.com" />
      </label>

      <!-- The secret is write-only: never loaded back, only set when creating -->
      <label v-if="!isEdit">
        Origin secret
        <input v-model="originSecret" type="password" autocomplete="new-password" />
      </label>

      <template v-if="isEdit">
        <label class="inline">
          <input v-model="cacheEnabled" type="checkbox" />
          Cache enabled
        </label>

        <label>
          Cache TTL (seconds, 0 to 86400)
          <input v-model.number="cacheTtl" type="number" />
        </label>

        <label>
          Rate limit (requests per minute, 1 to 10000)
          <input v-model.number="rateLimit" type="number" />
        </label>
      </template>

      <p v-if="error" class="error">{{ error }}</p>

      <button type="submit" :disabled="loading">{{ isEdit ? 'Save changes' : 'Create site' }}</button>
      <router-link to="/sites" class="cancel">Cancel</router-link>
    </form>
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

.cancel {
  margin-left: 12px;
}
</style>

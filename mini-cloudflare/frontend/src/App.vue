<script setup>
import { useRouter } from 'vue-router'
import { session, logout } from './auth.js'

const router = useRouter()

async function onLogout() {
  await logout()
  router.push('/login')
}
</script>

<template>
  <nav>
    <strong>Mini Cloudflare</strong>

    <span v-if="session.user">
      <router-link to="/sites">Sites</router-link>
      <router-link to="/sites/new">Add site</router-link>
      <router-link to="/change-password">Change password</router-link>
      <router-link to="/status">Status</router-link>
      <router-link v-if="session.user.role === 'admin'" to="/admin">Admin</router-link>
      <span class="who">{{ session.user.email }} ({{ session.user.role }})</span>
      <button @click="onLogout">Logout</button>
    </span>

    <span v-else>
      <router-link to="/login">Login</router-link>
      <router-link to="/register">Register</router-link>
      <router-link to="/status">Status</router-link>
    </span>
  </nav>

  <main>
    <router-view />
  </main>
</template>

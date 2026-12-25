<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { login } from '../auth.js'

const router = useRouter()
const route = useRoute()
const email = ref('')
const password = ref('')
const error = ref('')

async function onSubmit() {
  error.value = ''
  try {
    await login(email.value, password.value)
    router.push(route.query.next || '/sites')
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <h2>Login</h2>
  <p v-if="route.query.created" class="success">Account created</p>
  <form @submit.prevent="onSubmit">
    <label>Email</label>
    <input v-model="email" type="email" required />

    <label>Password</label>
    <input v-model="password" type="password" required />

    <button type="submit">Login</button>
  </form>
  <p class="error">{{ error }}</p>
</template>
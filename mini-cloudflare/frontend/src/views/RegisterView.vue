<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { apiPost } from '../api.js'

const router = useRouter()
const email = ref('')
const password = ref('')
const confirm = ref('')
const error = ref('')

async function onSubmit() 
{
  error.value = ''
  if (password.value !== confirm.value) 
  {
    error.value = 'Passwords do not match'
    return
  }
  try 
  {
    await apiPost('/auth/register', { email: email.value, password: password.value })
    router.push('/login?created=1')
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <h2>Register</h2>
  <form @submit.prevent="onSubmit">
    <label>Email</label>
    <input v-model="email" type="email" required />

    <label>Password (8 or more characters)</label>
    <input v-model="password" type="password" required />

    <label>Confirm password</label>
    <input v-model="confirm" type="password" required />

    <button type="submit">Register</button>
  </form>
  <p class="error">{{ error }}</p>
</template>
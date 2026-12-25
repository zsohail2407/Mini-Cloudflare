<script setup>
import { ref } from 'vue'
import { apiPost } from '../api.js'

const oldPassword = ref('')
const newPassword = ref('')
const error = ref('')
const message = ref('')

async function onSubmit() {
  error.value = ''
  message.value = ''
  try {
    await apiPost('/auth/change-password', {
      old_password: oldPassword.value,
      new_password: newPassword.value,
    })
    message.value = 'Password changed'
    oldPassword.value = ''
    newPassword.value = ''
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <h2>Change password</h2>
  <form @submit.prevent="onSubmit">
    <label>Old password</label>
    <input v-model="oldPassword" type="password" required />

    <label>New password (8 or more characters)</label>
    <input v-model="newPassword" type="password" required />

    <button type="submit">Change password</button>
  </form>
  <p class="error">{{ error }}</p>
  <p class="success">{{ message }}</p>
</template>

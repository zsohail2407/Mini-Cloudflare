<template>
  <nav>
    <strong>Mini Cloudflare</strong>
    <span>
      <router-link to="/login">Login</router-link>
      <router-link to="/register">Register</router-link>
      <router-link to="/sites">Sites</router-link>
      <router-link to="/status">Status</router-link>
    </span>
  </nav>

  <main>
    <router-view />
  </main>
</template>

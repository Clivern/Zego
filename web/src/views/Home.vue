<script setup>
import { ref, onMounted } from 'vue'
import { listOptions } from '@/api/options'

const options = ref([])
const error = ref('')

onMounted(async () => {
  try {
    options.value = await listOptions()
  } catch (err) {
    error.value = 'Could not load options.'
  }
})
</script>

<template>
  <main class="page">
    <table v-if="options.length" class="options">
      <thead>
        <tr>
          <th>Key</th>
          <th>Value</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="option in options" :key="option.key">
          <td><code>{{ option.key }}</code></td>
          <td>{{ String(option.value) }}</td>
        </tr>
      </tbody>
    </table>
    <p v-else-if="error" class="error">{{ error }}</p>
  </main>
</template>

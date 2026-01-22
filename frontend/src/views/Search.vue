<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-3xl font-bold text-white">Recherche avancée</h1>
      <p class="text-gray-400 mt-1">Recherchez dans tous les messages et événements</p>
    </div>
    
    <!-- Formulaire de recherche -->
    <div class="card">
      <div class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-300 mb-2">Rechercher</label>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Rechercher dans les messages..."
            class="input w-full"
            @keyup.enter="search"
          />
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">Date de début</label>
            <input
              v-model="dateFrom"
              type="datetime-local"
              class="input w-full"
            />
          </div>
          
          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">Date de fin</label>
            <input
              v-model="dateTo"
              type="datetime-local"
              class="input w-full"
            />
          </div>
        </div>
        
        <div class="flex items-center space-x-4">
          <label class="flex items-center">
            <input
              v-model="searchInMessages"
              type="checkbox"
              class="w-4 h-4 rounded border-dark-600 bg-dark-700"
            />
            <span class="ml-2 text-sm text-gray-300">Messages</span>
          </label>
          <label class="flex items-center">
            <input
              v-model="searchInUsernames"
              type="checkbox"
              class="w-4 h-4 rounded border-dark-600 bg-dark-700"
            />
            <span class="ml-2 text-sm text-gray-300">Noms d'utilisateur</span>
          </label>
        </div>
        
        <button @click="search" class="btn btn-primary w-full" :disabled="searching">
          <MagnifyingGlassIcon class="w-5 h-5 inline-block mr-2" />
          {{ searching ? 'Recherche...' : 'Rechercher' }}
        </button>
      </div>
    </div>
    
    <!-- Résultats -->
    <div v-if="hasSearched" class="card">
      <div class="flex items-center justify-between mb-6">
        <h3 class="text-xl font-bold text-white">
          Résultats ({{ results.length }})
        </h3>
      </div>
      
      <div v-if="searching" class="text-center py-12">
        <div class="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
      
      <div v-else-if="results.length === 0" class="text-center py-12">
        <MagnifyingGlassIcon class="w-16 h-16 text-gray-600 mx-auto mb-4" />
        <p class="text-gray-400">Aucun résultat trouvé</p>
      </div>
      
      <div v-else class="space-y-3">
        <div
          v-for="result in results"
          :key="`${result.type}-${result.content.id}`"
          class="p-4 bg-dark-700 rounded-lg hover:bg-dark-600 transition-colors"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1">
              <div class="flex items-center space-x-2 mb-2">
                <span class="badge badge-info text-xs">{{ result.type }}</span>
                <router-link
                  :to="`/sessions/${result.session_id}`"
                  class="text-sm text-primary-400 hover:text-primary-300"
                >
                  Session #{{ result.session_id }}
                </router-link>
                <span class="text-xs text-gray-500">{{ formatTime(result.timestamp) }}</span>
              </div>
              
              <div v-if="result.type === 'message'">
                <p class="text-sm font-medium text-white mb-1">@{{ result.content.username }}</p>
                <p class="text-gray-300">{{ result.content.message }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { searchAPI } from '@/api'
import { MagnifyingGlassIcon } from '@heroicons/vue/24/outline'
import { format } from 'date-fns'
import { fr } from 'date-fns/locale'

const searching = ref(false)
const hasSearched = ref(false)
const searchQuery = ref('')
const dateFrom = ref('')
const dateTo = ref('')
const searchInMessages = ref(true)
const searchInUsernames = ref(true)
const results = ref([])

const formatTime = (date) => {
  return format(new Date(date), 'dd/MM/yyyy HH:mm', { locale: fr })
}

const search = async () => {
  if (!searchQuery.value.trim()) return
  
  searching.value = true
  hasSearched.value = true
  
  try {
    const searchIn = []
    if (searchInMessages.value) searchIn.push('messages')
    if (searchInUsernames.value) searchIn.push('usernames')
    
    const payload = {
      query: searchQuery.value,
      search_in: searchIn
    }
    
    if (dateFrom.value) {
      payload.date_from = new Date(dateFrom.value).toISOString()
    }
    
    if (dateTo.value) {
      payload.date_to = new Date(dateTo.value).toISOString()
    }
    
    const response = await searchAPI.search(payload)
    results.value = response.data.results || []
  } catch (error) {
    console.error('Erreur lors de la recherche:', error)
  } finally {
    searching.value = false
  }
}
</script>

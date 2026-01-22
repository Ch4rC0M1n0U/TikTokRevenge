<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-3xl font-bold text-white">Sessions Live</h1>
      <p class="text-gray-400 mt-1">Historique des lives enregistrés</p>
    </div>
    
    <!-- Filtres -->
    <div class="card">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-300 mb-2">Compte</label>
          <select v-model="filters.username" class="input w-full">
            <option value="">Tous les comptes</option>
            <option v-for="acc in accounts" :key="acc.id" :value="acc.username">
              @{{ acc.username }}
            </option>
          </select>
        </div>
        
        <div>
          <label class="block text-sm font-medium text-gray-300 mb-2">Statut</label>
          <select v-model="filters.is_recording" class="input w-full">
            <option :value="null">Tous</option>
            <option :value="true">En cours</option>
            <option :value="false">Terminés</option>
          </select>
        </div>
        
        <div class="flex items-end">
          <button @click="loadSessions" class="btn btn-primary w-full">
            <MagnifyingGlassIcon class="w-5 h-5 inline-block mr-2" />
            Rechercher
          </button>
        </div>
      </div>
    </div>
    
    <!-- Liste des sessions -->
    <div class="card">
      <div v-if="loading" class="text-center py-12">
        <div class="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
      
      <div v-else-if="sessions.length === 0" class="text-center py-12">
        <VideoCameraIcon class="w-16 h-16 text-gray-600 mx-auto mb-4" />
        <p class="text-gray-400">Aucune session trouvée</p>
      </div>
      
      <div v-else class="space-y-3">
        <router-link
          v-for="session in sessions"
          :key="session.id"
          :to="`/sessions/${session.id}`"
          class="block p-6 bg-dark-700 rounded-lg hover:bg-dark-600 transition-colors"
        >
          <div class="flex items-start justify-between">
            <div class="flex-1">
              <div class="flex items-center space-x-3 mb-2">
                <h3 class="text-lg font-semibold text-white">
                  {{ session.title || 'Sans titre' }}
                </h3>
                <span
                  v-if="session.is_recording"
                  class="badge badge-danger flex items-center space-x-1"
                >
                  <span class="live-indicator"></span>
                  <span>LIVE</span>
                </span>
                <span v-else class="badge badge-info">Terminé</span>
              </div>
              
              <p class="text-sm text-gray-400 mb-3">
                Démarré {{ formatDate(session.started_at) }}
                <span v-if="session.ended_at">
                  • Durée: {{ formatDuration(session.started_at, session.ended_at) }}
                </span>
              </p>
              
              <div class="flex items-center space-x-6 text-sm">
                <div class="flex items-center space-x-2 text-gray-300">
                  <ChatBubbleBottomCenterTextIcon class="w-5 h-5 text-purple-400" />
                  <span>{{ formatNumber(session.total_messages) }} messages</span>
                </div>
                <div class="flex items-center space-x-2 text-gray-300">
                  <HeartIcon class="w-5 h-5 text-red-400" />
                  <span>{{ formatNumber(session.like_count) }} likes</span>
                </div>
                <div class="flex items-center space-x-2 text-gray-300">
                  <UserGroupIcon class="w-5 h-5 text-blue-400" />
                  <span>{{ session.viewer_count_peak }} spectateurs max</span>
                </div>
              </div>
            </div>
            
            <ChevronRightIcon class="w-6 h-6 text-gray-400" />
          </div>
        </router-link>
      </div>
      
      <!-- Pagination -->
      <div v-if="sessions.length > 0" class="flex justify-center mt-6 space-x-2">
        <button
          @click="previousPage"
          :disabled="offset === 0"
          class="btn btn-secondary"
          :class="{ 'opacity-50 cursor-not-allowed': offset === 0 }"
        >
          <ChevronLeftIcon class="w-5 h-5" />
        </button>
        <button
          @click="nextPage"
          :disabled="sessions.length < limit"
          class="btn btn-secondary"
          :class="{ 'opacity-50 cursor-not-allowed': sessions.length < limit }"
        >
          <ChevronRightIcon class="w-5 h-5" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { livesAPI } from '@/api'
import {
  VideoCameraIcon,
  MagnifyingGlassIcon,
  ChatBubbleBottomCenterTextIcon,
  HeartIcon,
  UserGroupIcon,
  ChevronRightIcon,
  ChevronLeftIcon
} from '@heroicons/vue/24/outline'
import { formatDistanceToNow, differenceInSeconds } from 'date-fns'
import { fr } from 'date-fns/locale'

const loading = ref(false)
const sessions = ref([])
const accounts = ref([])
const filters = ref({
  username: '',
  is_recording: null
})
const limit = 20
const offset = ref(0)

const formatNumber = (num) => {
  if (num >= 1000000) return `${(num / 1000000).toFixed(1)}M`
  if (num >= 1000) return `${(num / 1000).toFixed(1)}K`
  return num
}

const formatDate = (date) => {
  return formatDistanceToNow(new Date(date), { addSuffix: true, locale: fr })
}

const formatDuration = (start, end) => {
  const seconds = differenceInSeconds(new Date(end), new Date(start))
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  
  if (hours > 0) return `${hours}h ${minutes}min`
  return `${minutes}min`
}

const loadSessions = async () => {
  loading.value = true
  try {
    const params = {
      limit,
      offset: offset.value
    }
    
    if (filters.value.username) params.username = filters.value.username
    if (filters.value.is_recording !== null) params.is_recording = filters.value.is_recording
    
    const response = await livesAPI.listSessions(params)
    sessions.value = response.data
  } catch (error) {
    console.error('Erreur lors du chargement des sessions:', error)
  } finally {
    loading.value = false
  }
}

const nextPage = () => {
  offset.value += limit
  loadSessions()
}

const previousPage = () => {
  offset.value = Math.max(0, offset.value - limit)
  loadSessions()
}

const loadAccounts = async () => {
  try {
    const response = await livesAPI.listAccounts()
    accounts.value = response.data
  } catch (error) {
    console.error('Erreur lors du chargement des comptes:', error)
  }
}

onMounted(() => {
  loadAccounts()
  loadSessions()
})
</script>

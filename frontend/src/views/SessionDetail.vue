<template>
  <div class="space-y-6">
    <div class="flex items-center space-x-4">
      <router-link to="/sessions" class="text-gray-400 hover:text-white">
        <ChevronLeftIcon class="w-6 h-6" />
      </router-link>
      <div>
        <h1 class="text-3xl font-bold text-white">Détails de la session</h1>
        <p class="text-gray-400 mt-1">Session #{{ sessionId }}</p>
      </div>
    </div>
    
    <div v-if="loading" class="card text-center py-12">
      <div class="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
    </div>
    
    <template v-else-if="session">
      <!-- Informations de la session -->
      <div class="card">
        <div class="flex items-start justify-between mb-6">
          <div>
            <h2 class="text-2xl font-bold text-white">{{ session.title || 'Sans titre' }}</h2>
            <p class="text-gray-400 mt-1">@{{ session.account?.username }}</p>
          </div>
          <span
            v-if="session.is_recording"
            class="badge badge-danger flex items-center space-x-1"
          >
            <span class="live-indicator"></span>
            <span>LIVE</span>
          </span>
        </div>
        
        <div class="grid grid-cols-2 md:grid-cols-4 gap-6">
          <div>
            <p class="text-gray-400 text-sm">Démarré</p>
            <p class="text-white font-medium mt-1">{{ formatDateTime(session.started_at) }}</p>
          </div>
          <div v-if="session.ended_at">
            <p class="text-gray-400 text-sm">Terminé</p>
            <p class="text-white font-medium mt-1">{{ formatDateTime(session.ended_at) }}</p>
          </div>
          <div>
            <p class="text-gray-400 text-sm">Messages</p>
            <p class="text-white font-medium mt-1">{{ formatNumber(session.total_messages) }}</p>
          </div>
          <div>
            <p class="text-gray-400 text-sm">Likes</p>
            <p class="text-white font-medium mt-1">{{ formatNumber(session.like_count) }}</p>
          </div>
        </div>
      </div>
      
      <!-- Chat en temps réel -->
      <div class="card">
        <div class="flex items-center justify-between mb-6">
          <h3 class="text-xl font-bold text-white">Chat</h3>
          <div class="flex items-center space-x-2">
            <input
              v-model="chatSearch"
              type="text"
              placeholder="Rechercher..."
              class="input"
              @input="searchMessages"
            />
            <button @click="loadMessages" class="btn btn-secondary">
              <ArrowPathIcon class="w-5 h-5" :class="{ 'animate-spin': loadingMessages }" />
            </button>
          </div>
        </div>
        
        <div class="h-[500px] overflow-y-auto space-y-2 bg-dark-700 rounded-lg p-4">
          <div
            v-for="message in messages"
            :key="message.id"
            class="flex items-start space-x-3 p-3 rounded-lg hover:bg-dark-600 transition-colors"
          >
            <img
              :src="message.metadata?.avatar || 'https://via.placeholder.com/32'"
              :alt="message.username"
              class="w-8 h-8 rounded-full flex-shrink-0"
            />
            <div class="flex-1 min-w-0">
              <div class="flex items-center space-x-2 mb-1">
                <span class="font-medium text-white">{{ message.username }}</span>
                <span class="text-xs text-gray-500">{{ formatTime(message.timestamp) }}</span>
              </div>
              <p class="text-gray-300 text-sm break-words">{{ message.message }}</p>
            </div>
          </div>
          
          <div v-if="messages.length === 0" class="text-center py-12 text-gray-400">
            Aucun message
          </div>
        </div>
        
        <div class="flex justify-center mt-4 space-x-2">
          <button
            @click="loadMoreMessages"
            class="btn btn-secondary"
            :disabled="loadingMessages"
          >
            Charger plus de messages
          </button>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useWebSocketStore } from '@/stores/websocket'
import { livesAPI } from '@/api'
import {
  ChevronLeftIcon,
  ArrowPathIcon
} from '@heroicons/vue/24/outline'
import { format } from 'date-fns'
import { fr } from 'date-fns/locale'

const route = useRoute()
const wsStore = useWebSocketStore()
const sessionId = ref(parseInt(route.params.id))

const loading = ref(false)
const loadingMessages = ref(false)
const session = ref(null)
const messages = ref([])
const chatSearch = ref('')
const messagesOffset = ref(0)
const messagesLimit = 100

let unsubscribe = null

const formatNumber = (num) => {
  if (num >= 1000000) return `${(num / 1000000).toFixed(1)}M`
  if (num >= 1000) return `${(num / 1000).toFixed(1)}K`
  return num
}

const formatDateTime = (date) => {
  return format(new Date(date), 'dd/MM/yyyy HH:mm:ss', { locale: fr })
}

const formatTime = (date) => {
  return format(new Date(date), 'HH:mm:ss', { locale: fr })
}

const loadSession = async () => {
  loading.value = true
  try {
    const response = await livesAPI.getSessionDetail(sessionId.value)
    session.value = response.data.session
    messages.value = response.data.recent_messages || []
  } catch (error) {
    console.error('Erreur lors du chargement de la session:', error)
  } finally {
    loading.value = false
  }
}

const loadMessages = async () => {
  loadingMessages.value = true
  try {
    const params = {
      limit: messagesLimit,
      offset: messagesOffset.value
    }
    
    if (chatSearch.value) {
      params.search = chatSearch.value
    }
    
    const response = await livesAPI.getSessionMessages(sessionId.value, params)
    messages.value = response.data.messages || []
  } catch (error) {
    console.error('Erreur lors du chargement des messages:', error)
  } finally {
    loadingMessages.value = false
  }
}

const loadMoreMessages = () => {
  messagesOffset.value += messagesLimit
  loadMessages()
}

const searchMessages = () => {
  messagesOffset.value = 0
  loadMessages()
}

onMounted(async () => {
  await loadSession()
  
  // Écoute les nouveaux messages via WebSocket
  unsubscribe = wsStore.onMessage((data) => {
    if (data.type === 'chat_message' && data.data.session_id === sessionId.value) {
      // Ajoute le nouveau message en haut
      messages.value.unshift({
        id: Date.now(),
        ...data.data
      })
      
      // Limite le nombre de messages en mémoire
      if (messages.value.length > 500) {
        messages.value = messages.value.slice(0, 500)
      }
    }
  })
})

onUnmounted(() => {
  if (unsubscribe) {
    unsubscribe()
  }
})
</script>

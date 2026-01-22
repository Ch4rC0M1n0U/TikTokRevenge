<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-3xl font-bold text-white">Tableau de bord</h1>
        <p class="text-gray-400 mt-1">Vue d'ensemble de la surveillance TikTok</p>
      </div>
      
      <button
        @click="showAddAccountModal = true"
        class="btn btn-primary flex items-center space-x-2"
      >
        <PlusIcon class="w-5 h-5" />
        <span>Ajouter un compte</span>
      </button>
    </div>
    
    <!-- Statistiques -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      <div class="card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-gray-400 text-sm">Surveillances actives</p>
            <p class="text-3xl font-bold text-primary-400 mt-2">{{ monitorStatus?.active_count || 0 }}</p>
          </div>
          <div class="w-12 h-12 bg-primary-900/30 rounded-lg flex items-center justify-center">
            <VideoCameraIcon class="w-6 h-6 text-primary-400" />
          </div>
        </div>
      </div>
      
      <div class="card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-gray-400 text-sm">Lives en cours</p>
            <p class="text-3xl font-bold text-green-400 mt-2">{{ activeLivesCount }}</p>
          </div>
          <div class="w-12 h-12 bg-green-900/30 rounded-lg flex items-center justify-center">
            <SignalIcon class="w-6 h-6 text-green-400" />
          </div>
        </div>
      </div>
      
      <div class="card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-gray-400 text-sm">Sessions enregistrées</p>
            <p class="text-3xl font-bold text-blue-400 mt-2">{{ stats.total_sessions }}</p>
          </div>
          <div class="w-12 h-12 bg-blue-900/30 rounded-lg flex items-center justify-center">
            <FolderIcon class="w-6 h-6 text-blue-400" />
          </div>
        </div>
      </div>
      
      <div class="card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-gray-400 text-sm">Messages capturés</p>
            <p class="text-3xl font-bold text-purple-400 mt-2">{{ formatNumber(stats.total_messages) }}</p>
          </div>
          <div class="w-12 h-12 bg-purple-900/30 rounded-lg flex items-center justify-center">
            <ChatBubbleBottomCenterTextIcon class="w-6 h-6 text-purple-400" />
          </div>
        </div>
      </div>
    </div>
    
    <!-- Comptes surveillés -->
    <div class="card">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-xl font-bold text-white">Comptes surveillés</h2>
        <button @click="loadAccounts" class="text-gray-400 hover:text-white">
          <ArrowPathIcon class="w-5 h-5" :class="{ 'animate-spin': loading }" />
        </button>
      </div>
      
      <div v-if="loading" class="text-center py-12">
        <div class="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
        <p class="text-gray-400 mt-4">Chargement...</p>
      </div>
      
      <div v-else-if="accounts.length === 0" class="text-center py-12">
        <UserGroupIcon class="w-16 h-16 text-gray-600 mx-auto mb-4" />
        <p class="text-gray-400">Aucun compte surveillé</p>
        <button @click="showAddAccountModal = true" class="btn btn-primary mt-4">
          Ajouter votre premier compte
        </button>
      </div>
      
      <div v-else class="space-y-3">
        <div
          v-for="account in accounts"
          :key="account.id"
          class="flex items-center justify-between p-4 bg-dark-700 rounded-lg hover:bg-dark-600 transition-colors"
        >
          <div class="flex items-center space-x-4">
            <img
              :src="account.avatar_url || 'https://via.placeholder.com/48'"
              :alt="account.username"
              class="w-12 h-12 rounded-full"
            />
            <div>
              <p class="font-medium text-white">@{{ account.username }}</p>
              <p class="text-sm text-gray-400">{{ account.display_name || 'Nom non disponible' }}</p>
            </div>
          </div>
          
          <div class="flex items-center space-x-3">
            <span
              v-if="isMonitoring(account.username)"
              class="badge badge-success flex items-center space-x-1"
            >
              <span class="live-indicator"></span>
              <span>En surveillance</span>
            </span>
            <span v-else class="badge badge-info">Inactif</span>
            
            <button
              v-if="!isMonitoring(account.username)"
              @click="startMonitoring(account.username)"
              class="btn btn-primary text-sm"
              :disabled="loadingMonitor[account.username]"
            >
              <PlayIcon class="w-4 h-4" />
            </button>
            <button
              v-else
              @click="stopMonitoring(account.username)"
              class="btn btn-danger text-sm"
              :disabled="loadingMonitor[account.username]"
            >
              <StopIcon class="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Lives récents -->
    <div class="card">
      <h2 class="text-xl font-bold text-white mb-6">Lives récents</h2>
      
      <div v-if="recentSessions.length === 0" class="text-center py-12">
        <VideoCameraIcon class="w-16 h-16 text-gray-600 mx-auto mb-4" />
        <p class="text-gray-400">Aucune session enregistrée</p>
      </div>
      
      <div v-else class="space-y-3">
        <router-link
          v-for="session in recentSessions"
          :key="session.id"
          :to="`/sessions/${session.id}`"
          class="block p-4 bg-dark-700 rounded-lg hover:bg-dark-600 transition-colors"
        >
          <div class="flex items-center justify-between">
            <div class="flex-1">
              <div class="flex items-center space-x-2">
                <p class="font-medium text-white">{{ session.title || 'Sans titre' }}</p>
                <span
                  v-if="session.is_recording"
                  class="live-indicator"
                  title="En cours"
                ></span>
              </div>
              <p class="text-sm text-gray-400 mt-1">
                {{ formatDate(session.started_at) }}
                <span v-if="session.ended_at"> - {{ formatDuration(session.started_at, session.ended_at) }}</span>
              </p>
            </div>
            
            <div class="flex items-center space-x-6 text-sm text-gray-400">
              <div class="flex items-center space-x-1">
                <ChatBubbleBottomCenterTextIcon class="w-4 h-4" />
                <span>{{ session.total_messages }}</span>
              </div>
              <div class="flex items-center space-x-1">
                <HeartIcon class="w-4 h-4" />
                <span>{{ formatNumber(session.like_count) }}</span>
              </div>
              <div class="flex items-center space-x-1">
                <UserGroupIcon class="w-4 h-4" />
                <span>{{ session.viewer_count_peak }}</span>
              </div>
            </div>
          </div>
        </router-link>
      </div>
    </div>
    
    <!-- Modal Ajouter un compte -->
    <Teleport to="body">
      <div
        v-if="showAddAccountModal"
        class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
        @click.self="showAddAccountModal = false"
      >
        <div class="bg-dark-800 rounded-lg p-6 max-w-md w-full mx-4">
          <h3 class="text-xl font-bold text-white mb-4">Ajouter un compte à surveiller</h3>
          
          <form @submit.prevent="addAccount">
            <div class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">
                  Nom d'utilisateur TikTok
                </label>
                <input
                  v-model="newAccount.username"
                  type="text"
                  placeholder="@username"
                  class="input w-full"
                  required
                />
              </div>
              
              <div class="flex items-center">
                <input
                  v-model="newAccount.startMonitoring"
                  type="checkbox"
                  id="startMonitoring"
                  class="w-4 h-4 rounded border-dark-600 bg-dark-700 text-primary-600 focus:ring-primary-500"
                />
                <label for="startMonitoring" class="ml-2 text-sm text-gray-300">
                  Démarrer la surveillance immédiatement
                </label>
              </div>
            </div>
            
            <div class="flex space-x-3 mt-6">
              <button
                type="button"
                @click="showAddAccountModal = false"
                class="btn btn-secondary flex-1"
              >
                Annuler
              </button>
              <button
                type="submit"
                class="btn btn-primary flex-1"
                :disabled="addingAccount"
              >
                {{ addingAccount ? 'Ajout...' : 'Ajouter' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useWebSocketStore } from '@/stores/websocket'
import { livesAPI } from '@/api'
import {
  PlusIcon,
  VideoCameraIcon,
  SignalIcon,
  FolderIcon,
  ChatBubbleBottomCenterTextIcon,
  UserGroupIcon,
  ArrowPathIcon,
  PlayIcon,
  StopIcon,
  HeartIcon
} from '@heroicons/vue/24/outline'
import { formatDistanceToNow, differenceInSeconds, format } from 'date-fns'
import { fr } from 'date-fns/locale'

const wsStore = useWebSocketStore()

const loading = ref(false)
const accounts = ref([])
const monitorStatus = ref(null)
const recentSessions = ref([])
const stats = ref({
  total_sessions: 0,
  total_messages: 0
})

const showAddAccountModal = ref(false)
const addingAccount = ref(false)
const newAccount = ref({
  username: '',
  startMonitoring: true
})
const loadingMonitor = ref({})

const activeLivesCount = computed(() => {
  return monitorStatus.value?.monitors?.filter(m => m.has_active_session).length || 0
})

const isMonitoring = (username) => {
  return monitorStatus.value?.monitors?.some(m => m.username === username) || false
}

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

const loadAccounts = async () => {
  loading.value = true
  try {
    const response = await livesAPI.listAccounts()
    accounts.value = response.data
  } catch (error) {
    console.error('Erreur lors du chargement des comptes:', error)
  } finally {
    loading.value = false
  }
}

const loadMonitorStatus = async () => {
  try {
    const response = await livesAPI.getMonitorStatus()
    monitorStatus.value = response.data
  } catch (error) {
    console.error('Erreur lors du chargement du statut des moniteurs:', error)
  }
}

const loadRecentSessions = async () => {
  try {
    const response = await livesAPI.listSessions({ limit: 5 })
    recentSessions.value = response.data
    
    // Calcule les stats
    stats.value.total_sessions = response.data.length
    stats.value.total_messages = response.data.reduce((sum, s) => sum + s.total_messages, 0)
  } catch (error) {
    console.error('Erreur lors du chargement des sessions:', error)
  }
}

const addAccount = async () => {
  if (!newAccount.value.username.trim()) return
  
  addingAccount.value = true
  try {
    // Retire le @ si présent
    const username = newAccount.value.username.replace('@', '')
    
    await livesAPI.createAccount({ username })
    
    if (newAccount.value.startMonitoring) {
      await startMonitoring(username)
    }
    
    showAddAccountModal.value = false
    newAccount.value = { username: '', startMonitoring: true }
    
    await loadAccounts()
    await loadMonitorStatus()
  } catch (error) {
    console.error('Erreur lors de l\'ajout du compte:', error)
    alert('Erreur lors de l\'ajout du compte')
  } finally {
    addingAccount.value = false
  }
}

const startMonitoring = async (username) => {
  loadingMonitor.value[username] = true
  try {
    await livesAPI.startMonitoring(username)
    await loadMonitorStatus()
  } catch (error) {
    console.error('Erreur lors du démarrage de la surveillance:', error)
    alert('Erreur lors du démarrage de la surveillance')
  } finally {
    loadingMonitor.value[username] = false
  }
}

const stopMonitoring = async (username) => {
  loadingMonitor.value[username] = true
  try {
    await livesAPI.stopMonitoring(username)
    await loadMonitorStatus()
  } catch (error) {
    console.error('Erreur lors de l\'arrêt de la surveillance:', error)
    alert('Erreur lors de l\'arrêt de la surveillance')
  } finally {
    loadingMonitor.value[username] = false
  }
}

onMounted(async () => {
  await loadAccounts()
  await loadMonitorStatus()
  await loadRecentSessions()
  
  // Rafraîchit les données toutes les 30 secondes
  setInterval(() => {
    loadMonitorStatus()
    loadRecentSessions()
  }, 30000)
  
  // Écoute les événements WebSocket
  wsStore.onMessage((data) => {
    if (data.type === 'live_start' || data.type === 'live_end') {
      loadRecentSessions()
      loadMonitorStatus()
    }
  })
})
</script>

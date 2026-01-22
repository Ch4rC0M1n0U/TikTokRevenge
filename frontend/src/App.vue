<template>
  <div class="min-h-screen bg-dark-900">
    <nav class="bg-dark-800 border-b border-dark-700 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16">
          <div class="flex items-center">
            <router-link to="/" class="flex items-center space-x-3">
              <div class="w-10 h-10 bg-gradient-to-br from-primary-500 to-purple-600 rounded-lg flex items-center justify-center">
                <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </div>
              <div>
                <h1 class="text-xl font-bold text-white">TikTok OSINT</h1>
                <p class="text-xs text-gray-400">Live Monitoring System</p>
              </div>
            </router-link>
          </div>
          
          <div class="flex items-center space-x-4">
            <router-link
              v-for="link in navLinks"
              :key="link.path"
              :to="link.path"
              class="px-3 py-2 rounded-md text-sm font-medium transition-colors"
              :class="isActive(link.path) 
                ? 'bg-dark-700 text-primary-400' 
                : 'text-gray-300 hover:bg-dark-700 hover:text-white'"
            >
              <component :is="link.icon" class="w-5 h-5 inline-block mr-2" />
              {{ link.name }}
            </router-link>
            
            <div class="flex items-center space-x-2 px-3 py-2 bg-dark-700 rounded-lg">
              <div 
                class="w-2 h-2 rounded-full"
                :class="wsStore.connected ? 'bg-green-500 animate-pulse' : 'bg-red-500'"
              ></div>
              <span class="text-xs text-gray-400">
                {{ wsStore.connected ? 'Connecté' : 'Déconnecté' }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </nav>
    
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    
    <!-- Notifications Toast -->
    <div class="fixed bottom-4 right-4 z-50 space-y-2">
      <transition-group name="slide-up">
        <div
          v-for="notification in notifications"
          :key="notification.id"
          class="bg-dark-800 border rounded-lg shadow-lg p-4 max-w-sm"
          :class="{
            'border-green-500': notification.type === 'success',
            'border-blue-500': notification.type === 'info',
            'border-yellow-500': notification.type === 'warning',
            'border-red-500': notification.type === 'error',
          }"
        >
          <div class="flex items-start space-x-3">
            <div class="flex-shrink-0">
              <component :is="getNotificationIcon(notification.type)" class="w-6 h-6" />
            </div>
            <div class="flex-1">
              <p class="text-sm font-medium text-white">{{ notification.title }}</p>
              <p class="text-sm text-gray-400 mt-1">{{ notification.message }}</p>
            </div>
          </div>
        </div>
      </transition-group>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useWebSocketStore } from '@/stores/websocket'
import { 
  HomeIcon, 
  VideoCameraIcon, 
  MagnifyingGlassIcon, 
  DocumentArrowDownIcon,
  CheckCircleIcon,
  InformationCircleIcon,
  ExclamationTriangleIcon,
  XCircleIcon
} from '@heroicons/vue/24/outline'

const route = useRoute()
const wsStore = useWebSocketStore()
const notifications = ref([])

const navLinks = [
  { name: 'Tableau de bord', path: '/', icon: HomeIcon },
  { name: 'Sessions Live', path: '/sessions', icon: VideoCameraIcon },
  { name: 'Recherche', path: '/search', icon: MagnifyingGlassIcon },
  { name: 'Exports', path: '/exports', icon: DocumentArrowDownIcon },
]

const isActive = (path) => {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

const getNotificationIcon = (type) => {
  const icons = {
    success: CheckCircleIcon,
    info: InformationCircleIcon,
    warning: ExclamationTriangleIcon,
    error: XCircleIcon,
  }
  return icons[type] || InformationCircleIcon
}

const addNotification = (notification) => {
  const id = Date.now()
  notifications.value.push({ ...notification, id })
  
  setTimeout(() => {
    notifications.value = notifications.value.filter(n => n.id !== id)
  }, 5000)
}

onMounted(() => {
  wsStore.connect()
  
  // Écoute les événements WebSocket pour les notifications
  wsStore.onMessage((data) => {
    if (data.type === 'live_start') {
      addNotification({
        type: 'success',
        title: 'Live démarré',
        message: `@${data.data.username} a démarré un live`
      })
    } else if (data.type === 'live_end') {
      addNotification({
        type: 'info',
        title: 'Live terminé',
        message: `@${data.data.username} a terminé son live`
      })
    }
  })
})

onUnmounted(() => {
  wsStore.disconnect()
})
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: all 0.3s ease;
}

.slide-up-enter-from {
  transform: translateY(20px);
  opacity: 0;
}

.slide-up-leave-to {
  transform: translateX(100px);
  opacity: 0;
}
</style>

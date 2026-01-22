import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useWebSocketStore = defineStore('websocket', () => {
  const ws = ref(null)
  const connected = ref(false)
  const reconnectAttempts = ref(0)
  const maxReconnectAttempts = 5
  const reconnectDelay = 3000
  const messageHandlers = ref([])
  
  const connect = () => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws`
    
    try {
      ws.value = new WebSocket(wsUrl)
      
      ws.value.onopen = () => {
        console.log('✅ WebSocket connecté')
        connected.value = true
        reconnectAttempts.value = 0
      }
      
      ws.value.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          console.log('📨 Message WebSocket reçu:', data)
          
          // Notifie tous les handlers
          messageHandlers.value.forEach(handler => handler(data))
        } catch (error) {
          console.error('❌ Erreur de parsing du message WebSocket:', error)
        }
      }
      
      ws.value.onerror = (error) => {
        console.error('❌ Erreur WebSocket:', error)
      }
      
      ws.value.onclose = () => {
        console.log('🔌 WebSocket déconnecté')
        connected.value = false
        
        // Tentative de reconnexion
        if (reconnectAttempts.value < maxReconnectAttempts) {
          reconnectAttempts.value++
          console.log(`🔄 Reconnexion... (tentative ${reconnectAttempts.value}/${maxReconnectAttempts})`)
          setTimeout(connect, reconnectDelay)
        } else {
          console.error('❌ Impossible de se reconnecter après plusieurs tentatives')
        }
      }
    } catch (error) {
      console.error('❌ Erreur lors de la connexion WebSocket:', error)
    }
  }
  
  const disconnect = () => {
    if (ws.value) {
      ws.value.close()
      ws.value = null
      connected.value = false
    }
  }
  
  const send = (data) => {
    if (ws.value && connected.value) {
      ws.value.send(JSON.stringify(data))
    } else {
      console.error('❌ WebSocket non connecté')
    }
  }
  
  const onMessage = (handler) => {
    messageHandlers.value.push(handler)
    
    // Retourne une fonction pour désinscrire le handler
    return () => {
      const index = messageHandlers.value.indexOf(handler)
      if (index > -1) {
        messageHandlers.value.splice(index, 1)
      }
    }
  }
  
  return {
    connected,
    connect,
    disconnect,
    send,
    onMessage
  }
})

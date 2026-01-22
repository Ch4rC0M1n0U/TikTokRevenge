<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-3xl font-bold text-white">Exports</h1>
        <p class="text-gray-400 mt-1">Exportez vos données au format JSON</p>
      </div>
      
      <button @click="showCreateModal = true" class="btn btn-primary">
        <PlusIcon class="w-5 h-5 inline-block mr-2" />
        Nouvel export
      </button>
    </div>
    
    <!-- Liste des exports -->
    <div class="card">
      <div v-if="loading" class="text-center py-12">
        <div class="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
      
      <div v-else-if="exports.length === 0" class="text-center py-12">
        <DocumentArrowDownIcon class="w-16 h-16 text-gray-600 mx-auto mb-4" />
        <p class="text-gray-400">Aucun export</p>
      </div>
      
      <div v-else class="space-y-3">
        <div
          v-for="exp in exports"
          :key="exp.id"
          class="flex items-center justify-between p-4 bg-dark-700 rounded-lg"
        >
          <div class="flex-1">
            <p class="font-medium text-white">{{ exp.filename }}</p>
            <div class="flex items-center space-x-4 mt-2 text-sm text-gray-400">
              <span>{{ exp.export_type }}</span>
              <span>{{ exp.format.toUpperCase() }}</span>
              <span v-if="exp.file_size">{{ formatFileSize(exp.file_size) }}</span>
              <span>{{ formatTime(exp.created_at) }}</span>
            </div>
          </div>
          
          <div class="flex items-center space-x-3">
            <span
              class="badge"
              :class="{
                'badge-success': exp.status === 'completed',
                'badge-warning': exp.status === 'processing' || exp.status === 'pending',
                'badge-danger': exp.status === 'error'
              }"
            >
              {{ exp.status }}
            </span>
            
            <button
              v-if="exp.status === 'completed'"
              @click="downloadExport(exp.id, exp.filename)"
              class="btn btn-primary text-sm"
            >
              <ArrowDownTrayIcon class="w-4 h-4" />
            </button>
            
            <button
              @click="deleteExport(exp.id)"
              class="btn btn-danger text-sm"
            >
              <TrashIcon class="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Modal Créer un export -->
    <Teleport to="body">
      <div
        v-if="showCreateModal"
        class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
        @click.self="showCreateModal = false"
      >
        <div class="bg-dark-800 rounded-lg p-6 max-w-md w-full mx-4">
          <h3 class="text-xl font-bold text-white mb-4">Créer un export</h3>
          
          <form @submit.prevent="createExport">
            <div class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Type d'export</label>
                <select v-model="newExport.export_type" class="input w-full" required>
                  <option value="full">Export complet</option>
                  <option value="date_range">Par période</option>
                </select>
              </div>
              
              <div v-if="newExport.export_type === 'date_range'">
                <label class="block text-sm font-medium text-gray-300 mb-2">Date de début</label>
                <input v-model="newExport.date_from" type="datetime-local" class="input w-full" />
              </div>
              
              <div v-if="newExport.export_type === 'date_range'">
                <label class="block text-sm font-medium text-gray-300 mb-2">Date de fin</label>
                <input v-model="newExport.date_to" type="datetime-local" class="input w-full" />
              </div>
              
              <div>
                <label class="block text-sm font-medium text-gray-300 mb-2">Format</label>
                <select v-model="newExport.format" class="input w-full" required>
                  <option value="json">JSON</option>
                </select>
              </div>
            </div>
            
            <div class="flex space-x-3 mt-6">
              <button type="button" @click="showCreateModal = false" class="btn btn-secondary flex-1">
                Annuler
              </button>
              <button type="submit" class="btn btn-primary flex-1" :disabled="creating">
                {{ creating ? 'Création...' : 'Créer' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { exportsAPI } from '@/api'
import {
  PlusIcon,
  DocumentArrowDownIcon,
  ArrowDownTrayIcon,
  TrashIcon
} from '@heroicons/vue/24/outline'
import { format } from 'date-fns'
import { fr } from 'date-fns/locale'

const loading = ref(false)
const creating = ref(false)
const exports = ref([])
const showCreateModal = ref(false)
const newExport = ref({
  export_type: 'full',
  format: 'json',
  date_from: '',
  date_to: ''
})

const formatFileSize = (bytes) => {
  if (bytes >= 1024 * 1024 * 1024) return `${(bytes / (1024 * 1024 * 1024)).toFixed(2)} GB`
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
  if (bytes >= 1024) return `${(bytes / 1024).toFixed(2)} KB`
  return `${bytes} B`
}

const formatTime = (date) => {
  return format(new Date(date), 'dd/MM/yyyy HH:mm', { locale: fr })
}

const loadExports = async () => {
  loading.value = true
  try {
    const response = await exportsAPI.listExports()
    exports.value = response.data
  } catch (error) {
    console.error('Erreur lors du chargement des exports:', error)
  } finally {
    loading.value = false
  }
}

const createExport = async () => {
  creating.value = true
  try {
    const payload = {
      export_type: newExport.value.export_type,
      format: newExport.value.format
    }
    
    if (newExport.value.export_type === 'date_range') {
      if (newExport.value.date_from) {
        payload.date_from = new Date(newExport.value.date_from).toISOString()
      }
      if (newExport.value.date_to) {
        payload.date_to = new Date(newExport.value.date_to).toISOString()
      }
    }
    
    await exportsAPI.createExport(payload)
    showCreateModal.value = false
    newExport.value = {
      export_type: 'full',
      format: 'json',
      date_from: '',
      date_to: ''
    }
    
    await loadExports()
  } catch (error) {
    console.error('Erreur lors de la création de l\'export:', error)
    alert('Erreur lors de la création de l\'export')
  } finally {
    creating.value = false
  }
}

const downloadExport = async (exportId, filename) => {
  try {
    const response = await exportsAPI.downloadExport(exportId)
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
  } catch (error) {
    console.error('Erreur lors du téléchargement:', error)
    alert('Erreur lors du téléchargement')
  }
}

const deleteExport = async (exportId) => {
  if (!confirm('Êtes-vous sûr de vouloir supprimer cet export ?')) return
  
  try {
    await exportsAPI.deleteExport(exportId)
    await loadExports()
  } catch (error) {
    console.error('Erreur lors de la suppression:', error)
    alert('Erreur lors de la suppression')
  }
}

onMounted(() => {
  loadExports()
  
  // Rafraîchit automatiquement toutes les 10 secondes
  setInterval(loadExports, 10000)
})
</script>

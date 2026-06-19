<template>
  <div class="ron-companion-view">
    <!-- Header -->
    <header class="app-header">
      <div class="header-left">
        <div class="brand" @click="router.push('/')">MIROFISH</div>
      </div>
      <div class="header-center">
        <div class="view-title">RON COMPANION</div>
      </div>
      <div class="header-right">
        <LanguageSwitcher />
      </div>
    </header>

    <main class="companion-content">
      <!-- Ron's Visual Face -->
      <div class="ron-face-container">
        <div class="ron-face" :class="currentTone">
          <div class="eyes">
            <div class="eye left">
              <div class="pupil"></div>
            </div>
            <div class="eye right">
              <div class="pupil"></div>
            </div>
          </div>
          <div class="mouth" :class="{ talking: isTyping }"></div>
        </div>
        <div class="ron-status">{{ statusText }}</div>
      </div>

      <!-- Chat Interface -->
      <div class="chat-panel">
        <div class="chat-history" ref="chatHistory">
          <div v-if="messages.length === 0" class="welcome-message">
            <p>"Hey there! I'm Ron. I'm not perfect, but I'm here."</p>
          </div>
          <div
            v-for="(msg, idx) in messages"
            :key="idx"
            class="message-row"
            :class="msg.role"
          >
            <div class="message-bubble">
              {{ msg.content }}
            </div>
          </div>
        </div>

        <div class="chat-input-area">
          <input
            v-model="userInput"
            @keyup.enter="sendMessage"
            placeholder="Talk to Ron..."
            :disabled="isTyping"
          />
          <button @click="sendMessage" :disabled="isTyping || !userInput.trim()">
            <span v-if="!isTyping">SEND</span>
            <span v-else class="typing-dots">...</span>
          </button>
        </div>
      </div>

      <!-- Core Memory Sidebar -->
      <aside class="memory-sidebar">
        <div class="sidebar-header">
          <h3>CORE MEMORIES</h3>
        </div>
        <div class="memory-list">
          <div v-if="memories.length === 0" class="empty-memory">
            No core memories yet.
          </div>
          <div v-for="(memory, idx) in memories" :key="idx" class="memory-item">
            <span class="memory-summary">{{ memory.summary }}</span>
          </div>
        </div>
        <div class="memory-actions">
          <button @click="showAddMemory = true" class="add-memory-btn">+ Add Core Memory</button>
        </div>
      </aside>
    </main>

    <!-- Add Memory Modal -->
    <div v-if="showAddMemory" class="modal-overlay">
      <div class="modal">
        <h3>Store a Core Memory</h3>
        <select v-model="newMemory.category">
          <option value="daily">Daily</option>
          <option value="emotional">Emotional</option>
          <option value="dreams">Dreams</option>
          <option value="goals">Goals</option>
          <option value="fears">Fears</option>
        </select>
        <textarea v-model="newMemory.content" placeholder="What should Ron remember?"></textarea>
        <div class="modal-buttons">
          <button @click="showAddMemory = false" class="cancel">Cancel</button>
          <button @click="saveMemory" class="save" :disabled="!newMemory.content.trim()">Save</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import LanguageSwitcher from '../components/LanguageSwitcher.vue'
import axios from 'axios'

const router = useRouter()

// State
const userInput = ref('')
const isTyping = ref(false)
const currentTone = ref('interactive_and_funny')
const messages = ref([])
const memories = ref([])
const userId = ref('default_user') // Should ideally come from auth

const showAddMemory = ref(false)
const newMemory = ref({
  category: 'daily',
  content: ''
})

const statusText = computed(() => {
  if (isTyping.value) return 'Ron is thinking...'
  if (currentTone.value === 'calm_and_supportive') return 'Ron is listening calmly'
  if (currentTone.value === 'excited_and_playful') return 'Ron is excited!'
  return 'Ron is hanging out'
})

const chatHistory = ref(null)

// Methods
const sendMessage = async () => {
  if (!userInput.value.trim() || isTyping.value) return

  const messageText = userInput.value.trim()
  messages.value.push({ role: 'user', content: messageText })
  userInput.value = ''
  isTyping.value = true

  scrollToBottom()

  try {
    const response = await axios.post('/api/ron/chat', {
      user_id: userId.value,
      message: messageText
    })

    if (response.data.success) {
      const data = response.data.data
      messages.value.push({ role: 'assistant', content: data.response })
      currentTone.value = data.tone
    }
  } catch (error) {
    messages.value.push({ role: 'assistant', content: "Oops, my brain glitched for a second there!" })
  } finally {
    isTyping.value = false
    scrollToBottom()
  }
}

const saveMemory = async () => {
  try {
    const response = await axios.post('/api/ron/memory', {
      user_id: userId.value,
      category: newMemory.category,
      content: newMemory.content
    })

    if (response.data.success) {
      showAddMemory.value = false
      newMemory.value.content = ''
      await fetchMemories()
    }
  } catch (error) {
    console.error("Failed to save memory", error)
  }
}

const fetchMemories = async () => {
  try {
    const response = await axios.get(`/api/ron/memory?user_id=${userId.value}`)
    if (response.data.success) {
      memories.value = response.data.data.memories
    }
  } catch (error) {
    console.error("Failed to fetch memories", error)
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatHistory.value) {
      chatHistory.value.scrollTop = chatHistory.value.scrollHeight
    }
  })
}

onMounted(() => {
  fetchMemories()
})
</script>

<style scoped>
.ron-companion-view {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #FFF;
  font-family: 'Space Grotesk', 'Noto Sans SC', system-ui, sans-serif;
}

/* Header */
.app-header {
  height: 60px;
  border-bottom: 1px solid #EAEAEA;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
}

.brand {
  font-family: 'JetBrains Mono', monospace;
  font-weight: 800;
  font-size: 18px;
  cursor: pointer;
}

.view-title {
  font-weight: 700;
  letter-spacing: 2px;
  color: #FF5722;
}

/* Main Layout */
.companion-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

/* Ron's Face */
.ron-face-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #FAFAFA;
  border-right: 1px solid #EAEAEA;
}

.ron-face {
  width: 200px;
  height: 200px;
  background: #000;
  border-radius: 50%;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  transition: all 0.5s ease;
}

.eyes {
  display: flex;
  gap: 40px;
  margin-bottom: 20px;
}

.eye {
  width: 40px;
  height: 40px;
  background: #FFF;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.pupil {
  width: 20px;
  height: 20px;
  background: #000;
  border-radius: 50%;
  transition: all 0.2s ease;
}

.mouth {
  width: 60px;
  height: 10px;
  background: #FFF;
  border-radius: 5px;
}

/* Tones */
.ron-face.excited_and_playful {
  transform: scale(1.1);
  box-shadow: 0 0 20px rgba(255, 87, 34, 0.4);
}

.ron-face.calm_and_supportive {
  background: #333;
}

/* Chat Panel */
.chat-panel {
  width: 400px;
  display: flex;
  flex-direction: column;
  border-right: 1px solid #EAEAEA;
}

.chat-history {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.message-bubble {
  max-width: 85%;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.5;
}

.user .message-bubble {
  background: #F1F1F1;
  align-self: flex-end;
  border-bottom-right-radius: 2px;
}

.assistant .message-bubble {
  background: #FF5722;
  color: #FFF;
  align-self: flex-start;
  border-bottom-left-radius: 2px;
}

.chat-input-area {
  padding: 20px;
  border-top: 1px solid #EAEAEA;
  display: flex;
  gap: 10px;
}

.chat-input-area input {
  flex: 1;
  padding: 12px;
  border: 1px solid #DDD;
  border-radius: 8px;
  outline: none;
}

.chat-input-area button {
  padding: 0 20px;
  background: #000;
  color: #FFF;
  border: none;
  border-radius: 8px;
  font-weight: 700;
  cursor: pointer;
}

/* Memory Sidebar */
.memory-sidebar {
  width: 300px;
  display: flex;
  flex-direction: column;
  background: #FFF;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #EAEAEA;
}

.sidebar-header h3 {
  font-size: 12px;
  letter-spacing: 1px;
  color: #999;
  margin: 0;
}

.memory-list {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.memory-item {
  padding: 10px;
  border-bottom: 1px solid #F5F5F5;
  font-size: 13px;
  color: #333;
}

.add-memory-btn {
  width: 100%;
  padding: 15px;
  background: #F5F5F5;
  border: none;
  border-top: 1px solid #EAEAEA;
  cursor: pointer;
  font-weight: 600;
}

/* Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: #FFF;
  padding: 30px;
  border-radius: 12px;
  width: 400px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.modal textarea {
  height: 100px;
  padding: 12px;
  border: 1px solid #DDD;
  border-radius: 8px;
  resize: none;
}

.modal-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.modal-buttons button {
  padding: 10px 20px;
  border-radius: 6px;
  cursor: pointer;
}

.modal-buttons .save {
  background: #000;
  color: #FFF;
  border: none;
}
</style>

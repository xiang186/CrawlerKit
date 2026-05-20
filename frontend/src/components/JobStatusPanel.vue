<template>
  <div class="job-status-panel">
    <!-- Running -->
    <div v-if="status === 'running' || status === 'pending'" class="status-running">
      <span class="spinner" aria-label="抓取中"></span>
      <span>抓取中… 已抓取 <strong>{{ progress }}</strong> 条</span>
    </div>

    <!-- Completed -->
    <div v-else-if="status === 'completed'" class="status-completed">
      <span>✅ 抓取完成！</span>
      <a
        v-if="downloadUrl"
        :href="downloadUrl"
        class="btn-download"
        download
        @click.prevent="triggerDownload"
      >
        下载结果文件
      </a>
    </div>

    <!-- Failed -->
    <div v-else-if="status === 'failed'" class="status-failed">
      <span>❌ 抓取失败：{{ errorMessage }}</span>
    </div>

    <!-- Timeout -->
    <div v-else-if="timedOut" class="status-failed">
      <span>⏱ 任务超时，请检查后台状态或重新提交</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { getJobStatus, getDownloadUrl } from '../api'
import type { JobStatus } from '../types'

const props = defineProps<{
  jobId: string
}>()

const emit = defineEmits<{
  (e: 'done'): void
}>()

const POLL_INTERVAL_MS = 3000
const TIMEOUT_MS = 30 * 60 * 1000 // 30 minutes

const status = ref<JobStatus>('pending')
const progress = ref(0)
const errorMessage = ref('')
const downloadUrl = ref('')
const timedOut = ref(false)

let timerId: ReturnType<typeof setInterval> | null = null
let startTime = 0

async function poll() {
  if (Date.now() - startTime >= TIMEOUT_MS) {
    stopPolling()
    timedOut.value = true
    emit('done')
    return
  }

  try {
    const res = await getJobStatus(props.jobId)
    status.value = res.status
    progress.value = res.progress

    if (res.status === 'completed') {
      stopPolling()
      if (res.result_filename) {
        downloadUrl.value = getDownloadUrl(props.jobId)
      }
      emit('done')
    } else if (res.status === 'failed') {
      stopPolling()
      errorMessage.value = res.error_message ?? '未知错误'
      emit('done')
    }
  } catch (e) {
    // Network error — keep polling until timeout
  }
}

function stopPolling() {
  if (timerId !== null) {
    clearInterval(timerId)
    timerId = null
  }
}

function triggerDownload() {
  const a = document.createElement('a')
  a.href = downloadUrl.value
  a.download = ''
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
}

onMounted(() => {
  startTime = Date.now()
  poll()
  timerId = setInterval(poll, POLL_INTERVAL_MS)
})

onUnmounted(() => {
  stopPolling()
})
</script>

<style scoped>
.job-status-panel {
  padding: 1rem 1.25rem;
  border-radius: 8px;
  font-size: 0.92rem;
}

.status-running {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  color: #2d3748;
}

.status-completed {
  display: flex;
  align-items: center;
  gap: 1rem;
  color: #276749;
  background: #f0fff4;
  border: 1px solid #9ae6b4;
  border-radius: 6px;
  padding: 0.75rem 1rem;
}

.status-failed {
  color: #c53030;
  background: #fff5f5;
  border: 1px solid #feb2b2;
  border-radius: 6px;
  padding: 0.75rem 1rem;
}

.btn-download {
  padding: 0.4rem 1rem;
  background: #276749;
  color: #fff;
  border-radius: 5px;
  text-decoration: none;
  font-size: 0.88rem;
  font-weight: 500;
  transition: background 0.15s;
}

.btn-download:hover {
  background: #22543d;
}

.spinner {
  display: inline-block;
  width: 18px;
  height: 18px;
  border: 2px solid #ccc;
  border-top-color: #1a1a2e;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  flex-shrink: 0;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>

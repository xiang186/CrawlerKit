<template>
  <div class="crawler-selector">
    <!-- Loading state -->
    <div v-if="loading" class="state-box">
      <span class="spinner" aria-label="加载中"></span>
      <span>正在加载爬虫列表…</span>
    </div>

    <!-- Error state -->
    <div v-else-if="error" class="state-box error">
      <span>⚠️ 加载失败：{{ error }}</span>
      <button class="btn-retry" @click="loadCrawlers">重试</button>
    </div>

    <!-- Crawler list -->
    <template v-else>
      <div class="crawler-list">
        <button
          v-for="crawler in crawlers"
          :key="crawler.name"
          class="crawler-card"
          :class="{ active: selected?.name === crawler.name }"
          @click="select(crawler)"
        >
          <span class="crawler-label">{{ crawler.label }}</span>
          <span class="crawler-desc">{{ crawler.description }}</span>
        </button>
      </div>

      <!-- Param form area -->
      <div v-if="selected" class="form-area">
        <h2 class="form-title">{{ selected.label }}</h2>
        <p class="form-desc">{{ selected.description }}</p>

        <DynamicForm
          :params="selected.params"
          :disabled="submitting"
          @submit="onFormSubmit"
        />

        <JobStatusPanel
          v-if="currentJobId"
          :key="currentJobId"
          :job-id="currentJobId"
          class="status-panel"
          @done="onJobDone"
        />
      </div>

      <div v-else-if="crawlers.length === 0" class="state-box">
        暂无可用爬虫
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { fetchCrawlers, createJob } from '../api'
import type { CrawlerInfo } from '../types'
import DynamicForm from './DynamicForm.vue'
import JobStatusPanel from './JobStatusPanel.vue'

const crawlers = ref<CrawlerInfo[]>([])
const selected = ref<CrawlerInfo | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)
const submitting = ref(false)
const currentJobId = ref<string | null>(null)

async function loadCrawlers() {
  loading.value = true
  error.value = null
  try {
    crawlers.value = await fetchCrawlers()
    if (crawlers.value.length > 0 && !selected.value) {
      selected.value = crawlers.value[0]
    }
  } catch (e) {
    error.value = e instanceof Error ? e.message : '未知错误'
  } finally {
    loading.value = false
  }
}

function select(crawler: CrawlerInfo) {
  selected.value = crawler
  // Reset job state when switching crawlers
  currentJobId.value = null
  submitting.value = false
}

async function onFormSubmit(params: Record<string, string | number>) {
  if (!selected.value || submitting.value) return
  submitting.value = true
  currentJobId.value = null
  try {
    const { job_id } = await createJob(selected.value.name, params)
    currentJobId.value = job_id
  } catch (e) {
    submitting.value = false
    error.value = e instanceof Error ? e.message : '创建任务失败'
  }
}

function onJobDone() {
  submitting.value = false
}

onMounted(loadCrawlers)
</script>

<style scoped>
.crawler-selector {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.state-box {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1.5rem;
  background: #fff;
  border-radius: 8px;
  color: #555;
  font-size: 0.95rem;
}

.state-box.error {
  color: #c0392b;
  background: #fff5f5;
  border: 1px solid #fca5a5;
}

.btn-retry {
  margin-left: auto;
  padding: 0.35rem 0.9rem;
  border: 1px solid #c0392b;
  border-radius: 4px;
  background: transparent;
  color: #c0392b;
  cursor: pointer;
  font-size: 0.85rem;
}

.btn-retry:hover {
  background: #c0392b;
  color: #fff;
}

/* Spinner */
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

/* Crawler cards */
.crawler-list {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

.crawler-card {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  padding: 1rem 1.25rem;
  background: #fff;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  cursor: pointer;
  text-align: left;
  min-width: 180px;
  transition: border-color 0.15s, box-shadow 0.15s;
}

.crawler-card:hover {
  border-color: #1a1a2e;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.crawler-card.active {
  border-color: #1a1a2e;
  background: #f0f4ff;
}

.crawler-label {
  font-weight: 600;
  font-size: 1rem;
  color: #1a1a2e;
}

.crawler-desc {
  font-size: 0.82rem;
  color: #718096;
}

/* Form area */
.form-area {
  background: #fff;
  border-radius: 8px;
  padding: 1.5rem;
  border: 1px solid #e2e8f0;
}

.form-title {
  font-size: 1.15rem;
  font-weight: 600;
  margin-bottom: 0.4rem;
  color: #1a1a2e;
}

.form-desc {
  font-size: 0.88rem;
  color: #718096;
  margin-bottom: 1.25rem;
}

.status-panel {
  margin-top: 1.25rem;
}

@media (max-width: 600px) {
  .crawler-list {
    flex-direction: column;
  }

  .crawler-card {
    min-width: unset;
    width: 100%;
  }
}
</style>

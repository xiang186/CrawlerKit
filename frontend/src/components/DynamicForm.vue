<template>
  <form class="dynamic-form" @submit.prevent="handleSubmit" novalidate>
    <div
      v-for="param in params"
      :key="param.name"
      class="form-field"
    >
      <label :for="param.name" class="field-label">
        {{ param.label }}
        <span v-if="param.required" class="required-mark" aria-hidden="true">*</span>
      </label>

      <!-- textarea for cookie-like string fields -->
      <textarea
        v-if="param.type === 'string' && isCookieField(param.name)"
        :id="param.name"
        v-model="values[param.name]"
        :disabled="disabled"
        :placeholder="param.required ? '必填' : '可选'"
        rows="4"
        class="field-input field-textarea"
        :class="{ 'field-error': errors[param.name] }"
        @input="clearError(param.name)"
      />

      <!-- regular text input for other string fields -->
      <input
        v-else-if="param.type === 'string'"
        :id="param.name"
        type="text"
        v-model="values[param.name]"
        :disabled="disabled"
        :placeholder="param.required ? '必填' : '可选'"
        class="field-input"
        :class="{ 'field-error': errors[param.name] }"
        @input="clearError(param.name)"
      />

      <!-- number input for integer fields -->
      <input
        v-else-if="param.type === 'integer'"
        :id="param.name"
        type="number"
        v-model.number="values[param.name]"
        :disabled="disabled"
        :min="param.min"
        :max="param.max"
        :placeholder="param.required ? '必填' : '可选'"
        class="field-input"
        :class="{ 'field-error': errors[param.name] }"
        @input="clearError(param.name)"
      />

      <!-- select dropdown -->
      <select
        v-else-if="param.type === 'select'"
        :id="param.name"
        v-model="values[param.name]"
        :disabled="disabled"
        class="field-input field-select"
        :class="{ 'field-error': errors[param.name] }"
        @change="clearError(param.name)"
      >
        <option v-for="opt in param.options" :key="opt" :value="opt">{{ opt }}</option>
      </select>

      <p v-if="errors[param.name]" class="error-msg" role="alert">
        {{ errors[param.name] }}
      </p>
    </div>

    <button type="submit" class="btn-submit" :disabled="disabled">
      {{ disabled ? '抓取中…' : '开始抓取' }}
    </button>
  </form>
</template>

<script setup lang="ts">
import { reactive, watch } from 'vue'
import type { ParamDefinition } from '../types'

const props = defineProps<{
  params: ParamDefinition[]
  disabled: boolean
}>()

const emit = defineEmits<{
  (e: 'submit', values: Record<string, string | number>): void
}>()

// Initialize form values from defaults
const values = reactive<Record<string, string | number>>({})
const errors = reactive<Record<string, string>>({})

function initValues() {
  for (const param of props.params) {
    if (values[param.name] === undefined) {
      values[param.name] = param.default != null
        ? (param.default as string | number)
        : (param.type === 'select' && param.options?.length ? param.options[0] : '')
    }
  }
}

initValues()

watch(() => props.params, () => {
  initValues()
}, { deep: true })

function isCookieField(name: string): boolean {
  return name.toLowerCase().includes('cookie')
}

function clearError(name: string) {
  delete errors[name]
}

function validate(): boolean {
  let valid = true
  for (const param of props.params) {
    const val = values[param.name]
    if (param.required && (val === '' || val === null || val === undefined)) {
      errors[param.name] = `${param.label}不能为空`
      valid = false
      continue
    }
    if (param.type === 'integer' && val !== '' && val !== null && val !== undefined) {
      const num = Number(val)
      if (param.min !== undefined && num < param.min) {
        errors[param.name] = `${param.label}须在 ${param.min} 到 ${param.max} 之间`
        valid = false
        continue
      }
      if (param.max !== undefined && num > param.max) {
        errors[param.name] = `${param.label}须在 ${param.min} 到 ${param.max} 之间`
        valid = false
        continue
      }
    }
  }
  return valid
}

function handleSubmit() {
  if (!validate()) return
  emit('submit', { ...values })
}
</script>

<style scoped>
.dynamic-form {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.field-label {
  font-size: 0.9rem;
  font-weight: 500;
  color: #2d3748;
}

.required-mark {
  color: #e53e3e;
  margin-left: 2px;
}

.field-input {
  padding: 0.5rem 0.75rem;
  border: 1px solid #cbd5e0;
  border-radius: 6px;
  font-size: 0.9rem;
  color: #2d3748;
  background: #fff;
  transition: border-color 0.15s, box-shadow 0.15s;
  outline: none;
}

.field-input:focus {
  border-color: #1a1a2e;
  box-shadow: 0 0 0 2px rgba(26, 26, 46, 0.12);
}

.field-input:disabled {
  background: #f7fafc;
  color: #a0aec0;
  cursor: not-allowed;
}

.field-textarea {
  resize: vertical;
  min-height: 90px;
  font-family: monospace;
  font-size: 0.82rem;
}

.field-select {
  cursor: pointer;
}

.field-error {
  border-color: #e53e3e;
}

.field-error:focus {
  box-shadow: 0 0 0 2px rgba(229, 62, 62, 0.2);
}

.error-msg {
  font-size: 0.8rem;
  color: #e53e3e;
  margin: 0;
}

.btn-submit {
  align-self: flex-start;
  padding: 0.55rem 1.5rem;
  background: #1a1a2e;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 0.95rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.15s, opacity 0.15s;
}

.btn-submit:hover:not(:disabled) {
  background: #2d2d4e;
}

.btn-submit:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>

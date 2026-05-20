export interface ParamDefinition {
  name: string
  label: string
  type: 'string' | 'integer' | 'select'
  required: boolean
  default?: string | number | null
  min?: number
  max?: number
  options?: string[]
}

export interface CrawlerInfo {
  name: string
  label: string
  description: string
  params: ParamDefinition[]
}

export type JobStatus = 'pending' | 'running' | 'completed' | 'failed'

export interface JobStatusResponse {
  job_id: string
  status: JobStatus
  progress: number
  error_message?: string
  result_filename?: string
}

import type { CrawlerInfo, JobStatusResponse } from './types'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, options)
  if (!res.ok) {
    const text = await res.text().catch(() => res.statusText)
    throw new Error(`HTTP ${res.status}: ${text}`)
  }
  return res.json() as Promise<T>
}

export function fetchCrawlers(): Promise<CrawlerInfo[]> {
  return request<CrawlerInfo[]>('/api/crawlers')
}

export function createJob(
  crawlerName: string,
  params: Record<string, string | number>
): Promise<{ job_id: string }> {
  return request<{ job_id: string }>('/api/jobs', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ crawler_name: crawlerName, params }),
  })
}

export function getJobStatus(jobId: string): Promise<JobStatusResponse> {
  return request<JobStatusResponse>(`/api/jobs/${jobId}`)
}

export function getDownloadUrl(jobId: string): string {
  return `/api/jobs/${jobId}/download`
}

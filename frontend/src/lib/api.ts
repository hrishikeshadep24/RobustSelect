// API client with typed helpers
const BASE = '/api/v1'

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) throw new Error(`GET ${path} failed: ${res.status}`)
  return res.json()
}

async function post<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || `POST ${path} failed: ${res.status}`)
  }
  return res.json()
}

async function patch<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!res.ok) throw new Error(`PATCH ${path} failed: ${res.status}`)
  return res.json()
}

// ── Research ─────────────────────────────────────────────────────────────────
export const researchApi = {
  getDefinition: () => get('/research/definition'),
  getQuestions: () => get('/research/questions'),
  getObjectives: () => get('/research/objectives'),
  getDoNotRules: () => get('/research/do-not-rules'),
  getPipeline: () => get('/research/pipeline'),
}

// ── Literature ────────────────────────────────────────────────────────────────
export const literatureApi = {
  getPapers: (params?: Record<string, string>) => {
    const qs = params ? '?' + new URLSearchParams(params).toString() : ''
    return get(`/literature/papers${qs}`)
  },
  getPaper: (id: string) => get(`/literature/papers/${id}`),
  updateStatus: (id: string, status: string, notes?: string) =>
    patch(`/literature/papers/${id}/status?status=${status}${notes ? `&notes=${encodeURIComponent(notes)}` : ''}`),
  getCategories: () => get('/literature/categories'),
  getGap: () => get('/literature/gap'),
  exportMd: () => fetch(`${BASE}/literature/export/markdown`).then(r => r.text()),
  exportCsv: () => fetch(`${BASE}/literature/export/csv`).then(r => r.text()),
}

// ── Datasets ─────────────────────────────────────────────────────────────────
export const datasetsApi = {
  getRegistry: () => get('/datasets/registry'),
  getProvenance: () => get('/datasets/provenance'),
  getCharacteristics: () => get('/datasets/characteristics'),
  getDetails: (name: string) => get(`/datasets/details/${name}`),
  loadDataset: (name: string) => post(`/datasets/load/${name}`),
  loadAll: () => post('/datasets/load-all'),
  runSelection: (params: { target_n?: number; forced_keep?: string[]; forced_drop?: string[]; n_unseen?: number }) =>
    post('/datasets/select', params),
  getSelection: () => get('/datasets/selection'),
  setOverride: (name: string, action: string, reason?: string) =>
    patch(`/datasets/overrides/${name}?action=${action}&reason=${encodeURIComponent(reason || '')}`),
}

// ── Phase 1 ───────────────────────────────────────────────────────────────────
export const phase1Api = {
  getState: () => get('/phase1/state'),
  getChecklist: () => get('/phase1/checklist'),
  getDefaultConfig: () => get('/phase1/config/default'),
  getConfig: () => get('/phase1/config'),
  validate: () => post('/phase1/validate'),
  lock: () => post('/phase1/lock'),
  unlock: (reason?: string) => post(`/phase1/unlock${reason ? `?reason=${encodeURIComponent(reason)}` : ''}`),
  exportDocument: () => fetch(`${BASE}/phase1/export/document`).then(r => r.text()),
  calculateMetrics: (clean_f1: number, perturbed_f1: number) =>
    get(`/phase1/metrics/calculate?clean_f1=${clean_f1}&perturbed_f1=${perturbed_f1}`),
  getFeasibility: (n_datasets?: number) =>
    get(`/phase1/feasibility${n_datasets ? `?n_datasets=${n_datasets}` : ''}`),
}

// ── Phase 2 ───────────────────────────────────────────────────────────────────
export const phase2Api = {
  getStatus: () => get<any>('/phase2/status'),
  getResults: () => get<any>('/phase2/results'),
  getAggregated: () => get<any>('/phase2/aggregated'),
  exportCsv: () => fetch(`${BASE}/phase2/export/csv`).then(r => r.text()),
  run: (quickMode: boolean = false) => post<any>(`/phase2/run?quick_mode=${quickMode}`),
  reset: () => post<any>('/phase2/reset'),
}

// ── Phase 3 ───────────────────────────────────────────────────────────────────
export const phase3Api = {
  getStatus: () => get<any>('/phase3/status'),
  getResults: () => get<any>('/phase3/results'),
  getAggregated: () => get<any>('/phase3/aggregated'),
  exportCsv: () => fetch(`${BASE}/phase3/export/csv`).then(r => r.text()),
  run: (quick: boolean = false) => post<any>(`/phase3/run?quick=${quick}`),
  cancel: () => post<any>('/phase3/cancel'),
}

// ── Phase 6 ───────────────────────────────────────────────────────────────────
export const phase6Api = {
  getDatasets: () => get<{ datasets: any[] }>('/phase6/datasets'),
  getConditions: () => get<any>('/phase6/conditions'),
  recomputeWeights: (params: {
    dataset: string
    perturbation: string
    severity: number
    alpha: number
    formula?: string
    prior_source?: string
    prior_mode?: string
  }) => post<any>('/phase6/weights', params),
  getResults: () => get<any>('/phase6/results'),
  uploadCustom: async (formData: FormData) => {
    const res = await fetch(`${BASE}/phase6/custom`, {
      method: 'POST',
      body: formData,
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }))
      throw new Error(err.detail || `Upload failed: ${res.status}`)
    }
    return res.json()
  },
  getJob: (jobId: string) => get<any>(`/phase6/jobs/${jobId}`),
  cancelJob: (jobId: string) => post<any>(`/phase6/jobs/${jobId}/cancel`),
}

// ── Jobs ──────────────────────────────────────────────────────────────────────
export const jobsApi = {
  list: () => get('/jobs'),
  get: (id: string) => get(`/jobs/${id}`),
  streamUrl: (id: string) => `${BASE}/jobs/${id}/stream`,
}

// ── Phase 4 ───────────────────────────────────────────────────────────────────
export const phase4Api = {
  getSummary: () => get<any>('/phase4/summary'),
  getProfiles: () => get<any>('/phase4/profiles'),
  getMetafeatures: () => get<any>('/phase4/metafeatures'),
  getCorrelations: () => get<any>('/phase4/correlations'),
  getSimilarity: () => get<any>('/phase4/similarity'),
  getConsistency: () => get<any>('/phase4/consistency'),
}

// ── Phase 5 ───────────────────────────────────────────────────────────────────
export const phase5Api = {
  getSummary: () => get<any>('/phase5/summary'),
  getLodo: () => get<any>('/phase5/lodo'),
  getUnseen: () => get<any>('/phase5/unseen'),
  getKb: () => get<any>('/phase5/kb'),
  recommend: async (formData: FormData, signal?: AbortSignal) => {
    const res = await fetch(`${BASE}/phase5/recommend`, {
      method: 'POST',
      body: formData,
      signal,
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }))
      throw new Error(err.detail || `Recommendation failed: ${res.status}`)
    }
    return res.json()
  },
}

// ── Phase 7 & Evidence ────────────────────────────────────────────────────────
export const phase7Api = {
  getStatus: () => get<any>('/phase7/status'),
  bundleUrl: `${BASE}/phase7/bundle`,
}

export const evidenceApi = {
  getStatus: () => get<any>('/evidence/status'),
  bundleUrl: `${BASE}/evidence/bundle`,
}

// ── Methodology ───────────────────────────────────────────────────────────────
export const methodologyApi = {
  getContent: () => get<{ content: string }>('/methodology'),
}

// ── Health ────────────────────────────────────────────────────────────────────
export const healthApi = {
  check: () => get('/health' as string),
}

// ── User Datasets (Session-Scoped & Isolated) ──────────────────────────────────
export const userDatasetsApi = {
  inspect: async (file: File) => {
    const fd = new FormData()
    fd.append('file', file)
    const res = await fetch(`${BASE}/user_datasets/inspect`, {
      method: 'POST',
      body: fd,
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }))
      throw new Error(err.detail || `Inspect failed: ${res.status}`)
    }
    return res.json()
  },
  upload: async (formData: FormData, signal?: AbortSignal) => {
    const res = await fetch(`${BASE}/user_datasets/upload`, {
      method: 'POST',
      body: formData,
      signal,
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }))
      throw new Error(err.detail || `Upload failed: ${res.status}`)
    }
    return res.json()
  },
  list: () => get<{ count: number; datasets: any[] }>('/user_datasets/'),
  delete: (id: string) => fetch(`${BASE}/user_datasets/${id}`, { method: 'DELETE' }).then(r => r.json()),
  runRobustness: (id: string) => post<any>(`/user_datasets/${id}/robustness`),
  computeWeights: (id: string, alpha: number) => {
    const fd = new FormData()
    fd.append('alpha', alpha.toString())
    return fetch(`${BASE}/user_datasets/${id}/weights`, { method: 'POST', body: fd }).then(r => r.json())
  },
  whatIf: (id: string) => post<any>(`/user_datasets/${id}/what_if`),
}




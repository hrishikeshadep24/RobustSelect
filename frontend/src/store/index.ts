import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { PHASES, type Job, type Phase1State, type SelectionResult, type Phase } from '@/types'

type Theme = 'light' | 'dark' | 'system'

interface AppStore {
  // Theme
  theme: Theme
  setTheme: (theme: Theme) => void

  // Sidebar
  sidebarCollapsed: boolean
  toggleSidebar: () => void

  // Phases
  phases: Phase[]
  currentPhase: number
  setCurrentPhase: (phase: number) => void
  unlockPhase: (phaseId: number) => void

  // Phase 1 state
  phase1State: Phase1State | null
  setPhase1State: (state: Phase1State) => void

  // Selection state
  selectionResult: SelectionResult | null
  setSelectionResult: (result: SelectionResult | null) => void

  // Active jobs
  activeJobs: Job[]
  addJob: (job: Job) => void
  updateJob: (id: string, update: Partial<Job>) => void

  // Demo mode
  demoMode: boolean
  toggleDemoMode: () => void

  // Onboarding tour
  tourDone: boolean
  setTourDone: (done: boolean) => void

  // User Datasets
  userDatasets: any[]
  setUserDatasets: (datasets: any[]) => void
  removeUserDataset: (id: string) => void
  addUserDataset: (ds: any) => void

  // Autosave indicator
  lastSaved: string | null
  setLastSaved: (ts: string) => void
}

export const useAppStore = create<AppStore>()(
  persist(
    (set) => ({
      userDatasets: [],
      setUserDatasets: (datasets) => set({ userDatasets: datasets }),
      removeUserDataset: (id) => set((s) => ({ userDatasets: s.userDatasets.filter((d) => d.id !== id) })),
      addUserDataset: (ds) => set((s) => ({ userDatasets: [ds, ...s.userDatasets.filter((d) => d.id !== ds.id)] })),
      theme: 'dark',
      setTheme: (theme) => {
        set({ theme })
        const root = document.documentElement
        if (theme === 'system') {
          const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
          root.classList.toggle('dark', prefersDark)
        } else {
          root.classList.toggle('dark', theme === 'dark')
        }
      },

      sidebarCollapsed: false,
      toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),

      phases: PHASES,
      currentPhase: 1,
      setCurrentPhase: (phase) => set({ currentPhase: phase }),
      unlockPhase: (phaseId) => set((s) => ({
        phases: s.phases.map((p) => p.id === phaseId ? { ...p, status: 'available' } : p),
      })),

      phase1State: null,
      setPhase1State: (state) => set({ phase1State: state }),

      selectionResult: null,
      setSelectionResult: (result) => set({ selectionResult: result }),

      activeJobs: [],
      addJob: (job) => set((s) => ({ activeJobs: [job, ...s.activeJobs.slice(0, 9)] })),
      updateJob: (id, update) => set((s) => ({
        activeJobs: s.activeJobs.map((j) => j.id === id ? { ...j, ...update } : j),
      })),

      demoMode: false,
      toggleDemoMode: () => set((s) => ({ demoMode: !s.demoMode })),

      tourDone: false,
      setTourDone: (done) => set({ tourDone: done }),

      lastSaved: null,
      setLastSaved: (ts) => set({ lastSaved: ts }),
    }),
    {
      name: 'datasense-store',
      partialize: (s) => ({
        theme: s.theme,
        sidebarCollapsed: s.sidebarCollapsed,
        currentPhase: s.currentPhase,
        demoMode: s.demoMode,
        tourDone: s.tourDone,
      }),
    }
  )
)

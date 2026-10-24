import React, { useEffect, useState } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Sidebar } from '@/components/layout/Sidebar'
import { TopBar } from '@/components/layout/TopBar'
import Phase1Page from '@/pages/Phase1Page'
import Phase2Page from '@/pages/Phase2Page'
import Phase3Page from '@/pages/Phase3Page'
import Phase6Page from '@/pages/Phase6Page'
import PhasePlaceholderPage from '@/pages/PhasePlaceholderPage'
import { useAppStore } from '@/store'
import { phase1Api, jobsApi } from '@/lib/api'
import { cn } from '@/lib/utils'
import type { Job } from '@/types'

export default function App() {
  const { theme, sidebarCollapsed, phase1State, setPhase1State } = useAppStore()
  const [jobs, setJobs] = useState<Job[]>([])

  // Theme application
  useEffect(() => {
    const root = document.documentElement
    if (theme === 'dark') {
      root.classList.add('dark')
    } else if (theme === 'light') {
      root.classList.remove('dark')
    } else {
      // system
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
      if (prefersDark) {
        root.classList.add('dark')
      } else {
        root.classList.remove('dark')
      }
    }
  }, [theme])

  // CSS variable for dynamic sidebar width
  useEffect(() => {
    document.documentElement.style.setProperty(
      '--sidebar-width',
      sidebarCollapsed ? '56px' : '256px'
    )
  }, [sidebarCollapsed])

  // Initial state & periodic job polling
  useEffect(() => {
    const init = async () => {
      try {
        const state = await phase1Api.getState() as any
        if (state) setPhase1State(state)
      } catch {
        // Backend offline
      }
    }
    init()

    const pollJobs = async () => {
      try {
        const list = await jobsApi.list() as Job[]
        if (Array.isArray(list)) setJobs(list)
      } catch {
        // Ignore
      }
    }
    pollJobs()
    const interval = setInterval(pollJobs, 5000)
    return () => clearInterval(interval)
  }, [setPhase1State])

  const isLocked = Boolean(phase1State?.locked)

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-background text-foreground flex flex-col font-sans antialiased selection:bg-primary/20 selection:text-primary">
        {/* Fixed Left Sidebar */}
        <Sidebar phase1Locked={isLocked} />

        {/* Top Navbar */}
        <TopBar jobs={jobs} />

        {/* Main Content Area */}
        <main
          className={cn(
            'flex-1 pt-14 transition-all duration-300 min-h-screen flex flex-col',
            sidebarCollapsed ? 'pl-14' : 'pl-64'
          )}
        >
          <div className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <Routes>
              <Route path="/" element={<Navigate to="/phase/1" replace />} />
              <Route path="/phase/1" element={<Phase1Page />} />
              <Route path="/phase/2" element={<Phase2Page />} />
              <Route path="/phase/3" element={<Phase3Page />} />
              <Route path="/phase/6" element={<Phase6Page />} />
              <Route path="/phase/:id" element={<PhasePlaceholderPage />} />
              <Route path="*" element={<Navigate to="/phase/1" replace />} />
            </Routes>
          </div>
        </main>
      </div>
    </BrowserRouter>
  )
}

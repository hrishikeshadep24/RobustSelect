import React, { useEffect, useState, lazy, Suspense } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Sidebar } from '@/components/layout/Sidebar'
import { TopBar } from '@/components/layout/TopBar'
import { useAppStore } from '@/store'
import { phase1Api, jobsApi } from '@/lib/api'
import { cn } from '@/lib/utils'
import type { Job } from '@/types'

// Route-level code splitting with React.lazy
const HomePage = lazy(() => import('@/pages/HomePage'))
const DatasetsPage = lazy(() => import('@/pages/DatasetsPage'))
const BenchmarkPage = lazy(() => import('@/pages/BenchmarkPage'))
const RobustnessPage = lazy(() => import('@/pages/RobustnessPage'))
const InsightsPage = lazy(() => import('@/pages/InsightsPage'))
const RecommenderPage = lazy(() => import('@/pages/RecommenderPage'))
const EnsemblePage = lazy(() => import('@/pages/EnsemblePage'))
const EvidencePage = lazy(() => import('@/pages/EvidencePage'))
const MethodologyPage = lazy(() => import('@/pages/MethodologyPage'))
const AboutPage = lazy(() => import('@/pages/AboutPage'))
const NotFoundPage = lazy(() => import('@/pages/NotFoundPage'))

function PageFallback() {
  return (
    <div className="py-16 space-y-4 animate-pulse max-w-4xl mx-auto">
      <div className="h-8 bg-muted rounded w-1/3" />
      <div className="h-4 bg-muted rounded w-2/3" />
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 pt-6">
        <div className="h-24 bg-muted rounded-xl" />
        <div className="h-24 bg-muted rounded-xl" />
        <div className="h-24 bg-muted rounded-xl" />
        <div className="h-24 bg-muted rounded-xl" />
      </div>
      <div className="h-72 bg-muted rounded-xl mt-6" />
    </div>
  )
}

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
        const state = (await phase1Api.getState()) as any
        if (state) setPhase1State(state)
      } catch {
        // Backend offline / static mode
      }
    }
    init()

    const pollJobs = async () => {
      try {
        const list = (await jobsApi.list()) as Job[]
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
        {/* Skip Link for WCAG Accessibility */}
        <a
          href="#main-content"
          className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:px-4 focus:py-2 focus:bg-primary focus:text-primary-foreground focus:rounded-md focus:shadow-lg focus:outline-none focus:ring-2 focus:ring-ring"
        >
          Skip to main content
        </a>

        {/* Fixed Left Sidebar */}
        <Sidebar />

        {/* Top Navbar */}
        <TopBar jobs={jobs} />

        {/* Main Content Area */}
        <main
          id="main-content"
          tabIndex={-1}
          className={cn(
            'flex-1 pt-14 transition-all duration-300 min-h-screen flex flex-col pl-0',
            sidebarCollapsed ? 'md:pl-14' : 'md:pl-64'
          )}
        >
          <div className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <Suspense fallback={<PageFallback />}>
              <Routes>
                {/* Product Information Architecture */}
                <Route path="/" element={<HomePage />} />
                <Route path="/datasets" element={<DatasetsPage />} />
                <Route path="/benchmark" element={<BenchmarkPage />} />
                <Route path="/robustness" element={<RobustnessPage />} />
                <Route path="/insights" element={<InsightsPage />} />
                <Route path="/recommender" element={<RecommenderPage />} />
                <Route path="/ensemble" element={<EnsemblePage />} />
                <Route path="/evidence" element={<EvidencePage />} />
                <Route path="/method" element={<MethodologyPage />} />
                <Route path="/about" element={<AboutPage />} />

                {/* Legacy Phase URL Redirects */}
                <Route path="/phase/1" element={<Navigate to="/datasets" replace />} />
                <Route path="/phase/2" element={<Navigate to="/benchmark" replace />} />
                <Route path="/phase/3" element={<Navigate to="/robustness" replace />} />
                <Route path="/phase/4" element={<Navigate to="/insights" replace />} />
                <Route path="/phase/5" element={<Navigate to="/recommender" replace />} />
                <Route path="/phase/6" element={<Navigate to="/ensemble" replace />} />
                <Route path="/phase/7" element={<Navigate to="/evidence" replace />} />

                {/* 404 Catch-All */}
                <Route path="*" element={<NotFoundPage />} />
              </Routes>
            </Suspense>
          </div>
        </main>
      </div>
    </BrowserRouter>
  )
}

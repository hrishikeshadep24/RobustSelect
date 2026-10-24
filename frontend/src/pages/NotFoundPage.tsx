import React from 'react'
import { Link } from 'react-router-dom'
import { Compass, Home, ArrowLeft } from 'lucide-react'

export default function NotFoundPage() {
  return (
    <div className="py-20 text-center max-w-md mx-auto space-y-5 animate-in fade-in duration-300">
      <div className="w-16 h-16 rounded-2xl bg-muted/60 border border-border flex items-center justify-center mx-auto text-primary">
        <Compass size={32} />
      </div>
      <div className="space-y-2">
        <h1 className="text-4xl font-extrabold font-mono text-foreground">404</h1>
        <h2 className="text-lg font-bold text-foreground">Page Not Found</h2>
        <p className="text-xs text-muted-foreground leading-relaxed">
          The requested route does not exist. It may have been moved or reorganized as part of our information architecture redesign.
        </p>
      </div>

      <div className="pt-2 flex items-center justify-center gap-3">
        <Link
          to="/"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-xs font-semibold hover:opacity-90 transition-opacity"
        >
          <Home size={14} />
          <span>Return Home</span>
        </Link>
        <Link
          to="/benchmark"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border bg-card text-foreground text-xs font-medium hover:bg-muted transition-colors"
        >
          <span>Explore Benchmark</span>
        </Link>
      </div>
    </div>
  )
}

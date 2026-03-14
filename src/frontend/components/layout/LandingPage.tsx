'use client'

import { useState } from 'react'
import { Brain, Zap, GitBranch, Clock, BarChart3, Shield } from 'lucide-react'
import { useAuthStore } from '@/store/auth'
import { authApi } from '@/lib/api'

export function LandingPage() {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [form, setForm] = useState({ email: '', password: '', username: '', full_name: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { setAuth } = useAuthStore()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      if (mode === 'register') {
        await authApi.register(form)
      }
      const { data } = await authApi.login(form.email, form.password)
      const { data: user } = await authApi.me()
      setAuth(data.access_token, user)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900">
      {/* Header */}
      <header className="flex items-center justify-between px-8 py-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-blue-500 rounded-xl flex items-center justify-center">
            <Brain className="w-6 h-6 text-white" />
          </div>
          <span className="text-white text-xl font-bold">FlowMind</span>
        </div>
        <div className="flex gap-2">
          <button onClick={() => setMode('login')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${mode === 'login' ? 'bg-blue-500 text-white' : 'text-blue-200 hover:text-white'}`}>
            Sign In
          </button>
          <button onClick={() => setMode('register')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${mode === 'register' ? 'bg-blue-500 text-white' : 'text-blue-200 hover:text-white'}`}>
            Sign Up
          </button>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-8 py-12 grid lg:grid-cols-2 gap-16 items-center">
        {/* Hero */}
        <div>
          <div className="inline-flex items-center gap-2 bg-blue-500/20 text-blue-300 text-sm px-3 py-1 rounded-full mb-6 border border-blue-500/30">
            <Zap className="w-3 h-3" /> Resume your flow state in seconds
          </div>
          <h1 className="text-5xl font-bold text-white leading-tight mb-6">
            Never Lose Your{' '}
            <span className="text-blue-400">Mental Context</span>{' '}
            Again
          </h1>
          <p className="text-lg text-slate-300 mb-10 leading-relaxed">
            FlowMind captures your development context — open files, git state, linked issues, terminal history — 
            and uses AI to generate instant resumption briefs when you return from a break.
          </p>

          {/* Features */}
          <div className="grid grid-cols-2 gap-4">
            {[
              { icon: Brain, title: 'AI Resumption Briefs', desc: 'Instant "where I left off" summaries' },
              { icon: Clock, title: 'Flow Analytics', desc: 'Track focus time and interruptions' },
              { icon: GitBranch, title: 'Git-Aware', desc: 'Captures branch, diff, and commits' },
              { icon: BarChart3, title: 'Team Insights', desc: 'Anonymized productivity patterns' },
            ].map(({ icon: Icon, title, desc }) => (
              <div key={title} className="flex gap-3 p-4 bg-white/5 rounded-xl border border-white/10">
                <Icon className="w-5 h-5 text-blue-400 shrink-0 mt-0.5" />
                <div>
                  <div className="text-white text-sm font-medium">{title}</div>
                  <div className="text-slate-400 text-xs mt-0.5">{desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Auth Form */}
        <div className="bg-white/10 backdrop-blur-xl rounded-2xl p-8 border border-white/20">
          <h2 className="text-white text-2xl font-bold mb-2">
            {mode === 'login' ? 'Welcome back' : 'Create your account'}
          </h2>
          <p className="text-slate-400 text-sm mb-8">
            {mode === 'login' ? 'Sign in to access your contexts.' : 'Start capturing your dev flow.'}
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'register' && (
              <>
                <input
                  type="text"
                  placeholder="Username"
                  value={form.username}
                  onChange={e => setForm(f => ({ ...f, username: e.target.value }))}
                  className="w-full px-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder-slate-400 focus:outline-none focus:border-blue-400 transition-colors"
                  required
                />
                <input
                  type="text"
                  placeholder="Full name (optional)"
                  value={form.full_name}
                  onChange={e => setForm(f => ({ ...f, full_name: e.target.value }))}
                  className="w-full px-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder-slate-400 focus:outline-none focus:border-blue-400 transition-colors"
                />
              </>
            )}
            <input
              type="email"
              placeholder="Email address"
              value={form.email}
              onChange={e => setForm(f => ({ ...f, email: e.target.value }))}
              className="w-full px-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder-slate-400 focus:outline-none focus:border-blue-400 transition-colors"
              required
            />
            <input
              type="password"
              placeholder="Password"
              value={form.password}
              onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
              className="w-full px-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder-slate-400 focus:outline-none focus:border-blue-400 transition-colors"
              required
              minLength={8}
            />
            {error && (
              <div className="text-red-400 text-sm bg-red-500/10 border border-red-500/20 rounded-lg px-4 py-2">
                {error}
              </div>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full bg-blue-500 hover:bg-blue-400 text-white font-semibold py-3 rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Please wait...' : mode === 'login' ? 'Sign In' : 'Create Account'}
            </button>
          </form>

          <p className="text-slate-400 text-sm text-center mt-6">
            {mode === 'login' ? "Don't have an account? " : 'Already have an account? '}
            <button onClick={() => setMode(mode === 'login' ? 'register' : 'login')}
              className="text-blue-400 hover:text-blue-300 font-medium">
              {mode === 'login' ? 'Sign up free' : 'Sign in'}
            </button>
          </p>

          <div className="flex items-center gap-2 mt-6 text-slate-500 text-xs justify-center">
            <Shield className="w-3 h-3" />
            <span>Your context data stays private and encrypted</span>
          </div>
        </div>
      </div>
    </div>
  )
}

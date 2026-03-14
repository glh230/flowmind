'use client'

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Brain, Plus, Clock, GitBranch, Zap, LogOut, BarChart3, Archive, RefreshCw } from 'lucide-react'
import { contextsApi, type ContextCreate } from '@/lib/api'
import { useAuthStore } from '@/store/auth'

type Context = {
  id: string
  title: string
  project_name?: string
  branch_name?: string
  ai_summary?: string
  ai_next_steps: string[]
  open_files: string[]
  linked_issues: { id: string; title: string }[]
  is_archived: boolean
  updated_at: string
}

export function Dashboard() {
  const { user, logout } = useAuthStore()
  const qc = useQueryClient()
  const [showCreate, setShowCreate] = useState(false)
  const [resuming, setResuming] = useState<string | null>(null)
  const [resumptionData, setResumptionData] = useState<any>(null)

  const { data: contexts, isLoading } = useQuery({
    queryKey: ['contexts'],
    queryFn: () => contextsApi.list({ limit: 20 }).then(r => r.data as Context[]),
  })

  const resumeMutation = useMutation({
    mutationFn: (id: string) => contextsApi.resume(id).then(r => r.data),
    onSuccess: (data) => {
      setResuming(null)
      setResumptionData(data)
    },
  })

  const handleResume = (id: string) => {
    setResuming(id)
    resumeMutation.mutate(id)
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Nav */}
      <nav className="bg-white border-b border-gray-200 px-8 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-blue-500 rounded-lg flex items-center justify-center">
            <Brain className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-gray-900">FlowMind</span>
        </div>
        <div className="flex items-center gap-4">
          <span className="text-gray-500 text-sm">Hey, {user?.username} 👋</span>
          <button onClick={logout} className="flex items-center gap-1 text-gray-500 hover:text-gray-700 text-sm">
            <LogOut className="w-4 h-4" /> Sign out
          </button>
        </div>
      </nav>

      <div className="max-w-5xl mx-auto px-8 py-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Your Contexts</h1>
            <p className="text-gray-500 text-sm mt-1">Captured development contexts ready to resume</p>
          </div>
          <button
            onClick={() => setShowCreate(true)}
            className="flex items-center gap-2 bg-blue-500 text-white px-4 py-2 rounded-xl hover:bg-blue-600 transition-colors font-medium text-sm"
          >
            <Plus className="w-4 h-4" /> Capture Context
          </button>
        </div>

        {/* Resumption Modal */}
        {resumptionData && (
          <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-8">
            <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full p-8">
              <div className="flex items-center gap-2 mb-2">
                <Zap className="w-5 h-5 text-blue-500" />
                <span className="text-blue-500 text-sm font-medium">FlowMind Resumption Brief</span>
                <span className="ml-auto text-gray-400 text-xs">{resumptionData.time_since_capture}</span>
              </div>
              <h2 className="text-xl font-bold text-gray-900 mb-1">{resumptionData.title}</h2>
              {resumptionData.project_name && (
                <div className="flex items-center gap-2 text-sm text-gray-500 mb-4">
                  <GitBranch className="w-4 h-4" />
                  {resumptionData.project_name} · {resumptionData.branch_name}
                </div>
              )}
              <div className="bg-blue-50 border border-blue-100 rounded-xl p-4 mb-4 text-sm text-gray-700 leading-relaxed">
                {resumptionData.ai_summary}
              </div>
              <div>
                <h3 className="font-semibold text-gray-800 mb-2 text-sm">Next Steps</h3>
                <ul className="space-y-2">
                  {resumptionData.ai_next_steps.map((step: string, i: number) => (
                    <li key={i} className="flex gap-2 text-sm text-gray-700">
                      <span className="flex-shrink-0 w-5 h-5 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-xs font-bold">{i + 1}</span>
                      {step}
                    </li>
                  ))}
                </ul>
              </div>
              {resumptionData.open_files.length > 0 && (
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <h3 className="font-semibold text-gray-800 mb-2 text-sm">Open Files</h3>
                  <div className="flex flex-wrap gap-2">
                    {resumptionData.open_files.slice(0, 8).map((f: string) => (
                      <code key={f} className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded">{f.split('/').pop()}</code>
                    ))}
                  </div>
                </div>
              )}
              <button
                onClick={() => setResumptionData(null)}
                className="mt-6 w-full bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium py-2 rounded-xl transition-colors text-sm"
              >
                Close Brief
              </button>
            </div>
          </div>
        )}

        {/* Create Context Modal */}
        {showCreate && (
          <CreateContextModal
            onClose={() => setShowCreate(false)}
            onCreated={() => { setShowCreate(false); qc.invalidateQueries({ queryKey: ['contexts'] }) }}
          />
        )}

        {/* Contexts Grid */}
        {isLoading ? (
          <div className="text-center py-20 text-gray-400">Loading your contexts...</div>
        ) : contexts?.length === 0 ? (
          <div className="text-center py-20">
            <Brain className="w-16 h-16 text-gray-200 mx-auto mb-4" />
            <h2 className="text-gray-400 font-medium">No contexts yet</h2>
            <p className="text-gray-300 text-sm mt-2">Click "Capture Context" to save your first dev flow.</p>
          </div>
        ) : (
          <div className="grid gap-4">
            {contexts?.map(ctx => (
              <div key={ctx.id} className="flow-card p-6">
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      {ctx.project_name && (
                        <span className="flow-badge flow-tag-blue">{ctx.project_name}</span>
                      )}
                      {ctx.branch_name && (
                        <span className="flex items-center gap-1 text-xs text-gray-400">
                          <GitBranch className="w-3 h-3" /> {ctx.branch_name}
                        </span>
                      )}
                    </div>
                    <h3 className="font-semibold text-gray-900 text-lg">{ctx.title}</h3>
                    {ctx.ai_summary && (
                      <p className="text-gray-500 text-sm mt-1 line-clamp-2">{ctx.ai_summary}</p>
                    )}
                    <div className="flex items-center gap-4 mt-3 text-xs text-gray-400">
                      <span className="flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {new Date(ctx.updated_at).toLocaleDateString()}
                      </span>
                      {ctx.open_files.length > 0 && (
                        <span>{ctx.open_files.length} files</span>
                      )}
                      {ctx.linked_issues.length > 0 && (
                        <span>{ctx.linked_issues.length} issues</span>
                      )}
                    </div>
                  </div>
                  <div className="flex gap-2 ml-4 shrink-0">
                    <button
                      onClick={() => handleResume(ctx.id)}
                      disabled={resuming === ctx.id}
                      className="flex items-center gap-1 bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors text-sm font-medium disabled:opacity-50"
                    >
                      {resuming === ctx.id ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4" />}
                      Resume
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function CreateContextModal({ onClose, onCreated }: { onClose: () => void; onCreated: () => void }) {
  const [form, setForm] = useState<ContextCreate>({
    title: '',
    project_name: '',
    branch_name: '',
    open_files: [],
    notes: '',
  })
  const [filesText, setFilesText] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await contextsApi.create({
        ...form,
        open_files: filesText.split('\n').map(s => s.trim()).filter(Boolean),
      })
      onCreated()
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Failed to save context.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-8">
      <div className="bg-white rounded-2xl shadow-2xl max-w-lg w-full p-8">
        <h2 className="text-xl font-bold text-gray-900 mb-6">Capture Dev Context</h2>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            className="w-full border border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-blue-400"
            placeholder="Task title (e.g. Fix auth token refresh bug)"
            value={form.title}
            onChange={e => setForm(f => ({ ...f, title: e.target.value }))}
            required
          />
          <div className="grid grid-cols-2 gap-3">
            <input
              className="border border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-blue-400"
              placeholder="Project name"
              value={form.project_name}
              onChange={e => setForm(f => ({ ...f, project_name: e.target.value }))}
            />
            <input
              className="border border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-blue-400"
              placeholder="Branch (e.g. feature/auth-fix)"
              value={form.branch_name}
              onChange={e => setForm(f => ({ ...f, branch_name: e.target.value }))}
            />
          </div>
          <textarea
            className="w-full border border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-blue-400 h-20 resize-none"
            placeholder="Open files (one per line)"
            value={filesText}
            onChange={e => setFilesText(e.target.value)}
          />
          <textarea
            className="w-full border border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-blue-400 h-24 resize-none"
            placeholder="Quick notes — what were you working on? Any blockers?"
            value={form.notes}
            onChange={e => setForm(f => ({ ...f, notes: e.target.value }))}
          />
          {error && <p className="text-red-500 text-sm">{error}</p>}
          <div className="flex gap-3">
            <button type="button" onClick={onClose}
              className="flex-1 border border-gray-200 text-gray-700 py-3 rounded-xl hover:bg-gray-50 transition-colors text-sm font-medium">
              Cancel
            </button>
            <button type="submit" disabled={loading}
              className="flex-1 bg-blue-500 text-white py-3 rounded-xl hover:bg-blue-600 transition-colors text-sm font-medium disabled:opacity-50">
              {loading ? 'Saving...' : 'Capture & Generate Brief'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

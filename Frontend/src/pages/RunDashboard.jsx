import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getRun } from '../api'
import { CheckCircle, XCircle, Loader2, Clock } from 'lucide-react'

const NODE_LABELS = {
  start: 'Initializing',
  market_researcher: 'Researching Market',
  opportunity_finder: 'Finding Opportunities',
  validator: 'Validating Opportunity',
  competitor_researcher: 'Researching Competitors',
  competitor_finder: 'Analyzing Competitors',
  landing_page_generator: 'Generating Landing Page',
  ad_researcher: 'Researching Ad Strategies',
  ad_copy_generator: 'Writing Ad Copy',
  content_calendar_generator: 'Building Content Calendar',
  traction_tracker: 'Setting Up Traction',
  done: 'Complete',
}

export default function RunDashboard() {
  const { runId } = useParams()
  const { data: run, isLoading } = useQuery({
    queryKey: ['run', runId],
    queryFn: () => getRun(runId),
    refetchInterval: (q) => {
      const status = q.state.data?.status
      return status === 'running' ? 3000 : false
    },
  })

  if (isLoading) return <div className="flex justify-center py-20"><Loader2 className="animate-spin w-8 h-8 text-indigo-500" /></div>
  if (!run) return <p className="text-red-400 text-center py-20">Run not found</p>

  const isRunning = run.status === 'running'
  const isFailed = run.status === 'failed'
  const isComplete = run.status === 'completed'

  const allNodes = [
    'market_researcher', 'opportunity_finder', 'validator',
    'competitor_researcher', 'competitor_finder',
    'landing_page_generator', 'ad_researcher', 'ad_copy_generator',
    'content_calendar_generator', 'traction_tracker',
  ]

  const currentIdx = allNodes.indexOf(run.current_node)

  return (
    <div className="max-w-3xl mx-auto mt-10">
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-8 mb-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-bold text-white">{run.niche}</h1>
            {run.target_audience && <p className="text-gray-400 mt-1">Audience: {run.target_audience}</p>}
          </div>
          <span className={`px-3 py-1 rounded-full text-sm font-medium ${
            isComplete ? 'bg-green-900 text-green-300' :
            isFailed ? 'bg-red-900 text-red-300' :
            'bg-indigo-900 text-indigo-300'
          }`}>
            {run.status}
          </span>
        </div>

        <div className="space-y-3">
          {allNodes.map((node, i) => {
            const done = isComplete || i < currentIdx
            const active = isRunning && i === currentIdx
            const failed = isFailed && i === currentIdx
            return (
              <div key={node} className="flex items-center gap-3">
                {done ? <CheckCircle className="w-5 h-5 text-green-500 shrink-0" /> :
                 active ? <Loader2 className="w-5 h-5 text-indigo-500 animate-spin shrink-0" /> :
                 failed ? <XCircle className="w-5 h-5 text-red-500 shrink-0" /> :
                 <Clock className="w-5 h-5 text-gray-600 shrink-0" />}
                <span className={`text-sm ${done ? 'text-green-400' : active ? 'text-white font-medium' : failed ? 'text-red-400' : 'text-gray-500'}`}>
                  {NODE_LABELS[node] || node}
                </span>
              </div>
            )
          })}
        </div>

        {run.error && (
          <div className="mt-6 bg-red-900/30 border border-red-800 rounded-lg p-4">
            <p className="text-red-400 text-sm">{run.error}</p>
          </div>
        )}
      </div>

      {isComplete && (
        <div className="grid grid-cols-2 gap-4">
          <Link to={`/run/${runId}/landing`} className="bg-gray-900 border border-gray-800 rounded-lg p-4 hover:border-indigo-600 transition-colors text-center">
            <span className="text-white font-medium">Landing Page</span>
          </Link>
          <Link to={`/run/${runId}/ads`} className="bg-gray-900 border border-gray-800 rounded-lg p-4 hover:border-indigo-600 transition-colors text-center">
            <span className="text-white font-medium">Ad Copy</span>
          </Link>
          <Link to={`/run/${runId}/calendar`} className="bg-gray-900 border border-gray-800 rounded-lg p-4 hover:border-indigo-600 transition-colors text-center">
            <span className="text-white font-medium">Content Calendar</span>
          </Link>
          <Link to={`/run/${runId}/competitors`} className="bg-gray-900 border border-gray-800 rounded-lg p-4 hover:border-indigo-600 transition-colors text-center">
            <span className="text-white font-medium">Competitors</span>
          </Link>
          <Link to={`/run/${runId}/traction`} className="bg-gray-900 border border-gray-800 rounded-lg p-4 hover:border-indigo-600 transition-colors text-center col-span-2">
            <span className="text-white font-medium">Traction Dashboard</span>
          </Link>
        </div>
      )}
    </div>
  )
}

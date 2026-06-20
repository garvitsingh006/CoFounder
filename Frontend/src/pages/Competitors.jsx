import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getAssets } from '../api'
import { Loader2, TrendingUp, TrendingDown } from 'lucide-react'

export default function Competitors() {
  const { runId } = useParams()
  const { data: assets, isLoading } = useQuery({
    queryKey: ['assets', runId],
    queryFn: () => getAssets(runId),
  })

  if (isLoading) return <div className="flex justify-center py-20"><Loader2 className="animate-spin w-8 h-8 text-indigo-500" /></div>
  const competitors = assets?.competitor_report?.competitors || []
  if (!competitors.length) return <p className="text-gray-400 text-center py-20">No competitor data generated yet</p>

  return (
    <div className="mt-6">
      <h2 className="text-xl font-bold text-white mb-6">Competitor Analysis</h2>
      <div className="space-y-4">
        {competitors.map((c, i) => (
          <div key={i} className="bg-gray-900 border border-gray-800 rounded-xl p-6">
            <h3 className="text-lg font-semibold text-white mb-3">{c.name}</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-gray-500 font-medium">Positioning</span>
                <p className="text-gray-300 mt-1">{c.positioning}</p>
              </div>
              <div>
                <span className="text-gray-500 font-medium">Pricing</span>
                <p className="text-gray-300 mt-1">{c.pricing}</p>
              </div>
              <div>
                <span className="text-gray-500 font-medium">Content Strategy</span>
                <p className="text-gray-300 mt-1">{c.content_strategy}</p>
              </div>
              <div className="flex gap-6">
                <div className="flex-1">
                  <span className="flex items-center gap-1 text-green-500 font-medium text-xs"><TrendingUp className="w-3 h-3" /> Strengths</span>
                  <p className="text-gray-300 mt-1">{c.strengths}</p>
                </div>
                <div className="flex-1">
                  <span className="flex items-center gap-1 text-red-500 font-medium text-xs"><TrendingDown className="w-3 h-3" /> Weaknesses</span>
                  <p className="text-gray-300 mt-1">{c.weaknesses}</p>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

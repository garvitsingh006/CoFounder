import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getTraction, logTraction } from '../api'
import { Loader2 } from 'lucide-react'
import { useForm } from 'react-hook-form'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function TractionDashboard() {
  const { runId } = useParams()
  const queryClient = useQueryClient()
  const { data, isLoading } = useQuery({
    queryKey: ['traction', runId],
    queryFn: () => getTraction(runId),
  })

  const mutation = useMutation({
    mutationFn: (d) => logTraction(runId, d),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['traction', runId] }),
  })

  const { register, handleSubmit, reset } = useForm()

  if (isLoading) return <div className="flex justify-center py-20"><Loader2 className="animate-spin w-8 h-8 text-indigo-500" /></div>

  const summary = data?.summary || {}
  const metrics = data?.metrics || []
  const chartData = [...metrics].reverse().map((m, i) => ({
    name: `#${i + 1}`,
    impressions: m.impressions,
    clicks: m.clicks,
    conversions: m.conversions,
  }))

  return (
    <div className="mt-6">
      <h2 className="text-xl font-bold text-white mb-6">Traction Dashboard</h2>
      <div className="bg-yellow-900/30 border border-yellow-800 rounded-lg p-3 mb-6">
        <p className="text-yellow-300 text-sm">Simulated data. Connect real integrations (Google Analytics, Meta Ads API, Stripe) for live metrics.</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Impressions', value: summary.total_impressions || 0 },
          { label: 'Clicks', value: summary.total_clicks || 0 },
          { label: 'Conversions', value: summary.total_conversions || 0 },
          { label: 'Revenue', value: `$${(summary.total_revenue || 0).toFixed(2)}` },
        ].map(s => (
          <div key={s.label} className="bg-gray-900 border border-gray-800 rounded-lg p-4 text-center">
            <p className="text-gray-500 text-xs mb-1">{s.label}</p>
            <p className="text-2xl font-bold text-white">{s.value}</p>
          </div>
        ))}
      </div>

      {chartData.length > 0 && (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 mb-8">
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="name" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151', borderRadius: '8px' }} />
              <Bar dataKey="impressions" fill="#6366F1" />
              <Bar dataKey="clicks" fill="#22D3EE" />
              <Bar dataKey="conversions" fill="#34D399" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <h3 className="text-white font-medium mb-4">Log Metrics</h3>
        <form onSubmit={handleSubmit((d) => { mutation.mutate(d); reset() })} className="grid grid-cols-2 md:grid-cols-5 gap-3">
          <input {...register('impressions', { valueAsNumber: true })} type="number" placeholder="Impressions" className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm" />
          <input {...register('clicks', { valueAsNumber: true })} type="number" placeholder="Clicks" className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm" />
          <input {...register('conversions', { valueAsNumber: true })} type="number" placeholder="Conversions" className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm" />
          <input {...register('revenue', { valueAsNumber: true })} type="number" step="0.01" placeholder="Revenue" className="bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm" />
          <button type="submit" className="bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium">Log</button>
        </form>
      </div>
    </div>
  )
}

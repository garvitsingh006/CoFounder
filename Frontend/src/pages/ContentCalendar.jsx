import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getAssets } from '../api'
import { Loader2, Download } from 'lucide-react'

const PLATFORM_COLORS = {
  Instagram: 'bg-pink-900/50 text-pink-300',
  TikTok: 'bg-gray-800 text-cyan-300',
  LinkedIn: 'bg-blue-900/50 text-blue-300',
  'Twitter/X': 'bg-sky-900/50 text-sky-300',
  YouTube: 'bg-red-900/50 text-red-300',
}

export default function ContentCalendar() {
  const { runId } = useParams()
  const { data: assets, isLoading } = useQuery({
    queryKey: ['assets', runId],
    queryFn: () => getAssets(runId),
  })

  if (isLoading) return <div className="flex justify-center py-20"><Loader2 className="animate-spin w-8 h-8 text-indigo-500" /></div>
  const entries = assets?.content_calendar?.entries || []
  if (!entries.length) return <p className="text-gray-400 text-center py-20">No content calendar generated yet</p>

  const handleCSV = () => {
    const header = 'Day,Platform,Format,Topic,Hook,Posting Time'
    const rows = entries.map(e => `${e.day},"${e.platform}","${e.format}","${e.topic}","${e.hook}","${e.posting_time}"`)
    const csv = [header, ...rows].join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'content-calendar.csv'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="mt-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-bold text-white">30-Day Content Calendar</h2>
        <button
          onClick={handleCSV}
          className="flex items-center gap-2 bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded-lg text-sm"
        >
          <Download className="w-4 h-4" /> Export CSV
        </button>
      </div>
      <div className="space-y-3">
        {entries.map((e, i) => (
          <div key={i} className="bg-gray-900 border border-gray-800 rounded-lg p-4 flex gap-4">
            <div className="text-center shrink-0 w-12">
              <div className="text-2xl font-bold text-white">D{e.day}</div>
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-1">
                <span className={`text-xs px-2 py-0.5 rounded ${PLATFORM_COLORS[e.platform] || 'bg-gray-800 text-gray-300'}`}>
                  {e.platform}
                </span>
                <span className="text-xs text-gray-500">{e.format}</span>
                <span className="text-xs text-gray-600 ml-auto">{e.posting_time}</span>
              </div>
              <h4 className="text-white font-medium text-sm">{e.topic}</h4>
              <p className="text-gray-400 text-xs mt-1 truncate">{e.hook}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

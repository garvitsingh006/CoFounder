import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getAssets } from '../api'
import { Loader2, ExternalLink } from 'lucide-react'

export default function LandingPreview() {
  const { runId } = useParams()
  const { data: assets, isLoading } = useQuery({
    queryKey: ['assets', runId],
    queryFn: () => getAssets(runId),
  })

  if (isLoading) return <div className="flex justify-center py-20"><Loader2 className="animate-spin w-8 h-8 text-indigo-500" /></div>
  if (!assets?.landing_page) return <p className="text-gray-400 text-center py-20">No landing page generated yet</p>

  const handleDownload = () => {
    const blob = new Blob([assets.landing_page], { type: 'text/html' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'landing-page.html'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="mt-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-white">Landing Page Preview</h2>
        <div className="flex gap-3">
          <button
            onClick={handleDownload}
            className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg text-sm font-medium"
          >
            <ExternalLink className="w-4 h-4" /> Download HTML
          </button>
        </div>
      </div>
      <div className="bg-white rounded-xl overflow-hidden border border-gray-800">
        <iframe
          srcDoc={assets.landing_page}
          className="w-full h-[80vh] border-0"
          title="Landing Page Preview"
        />
      </div>
    </div>
  )
}

import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { getAssets } from '../api'
import { Loader2, Copy, Check } from 'lucide-react'
import { useState } from 'react'

function VariantCard({ variant }) {
  const [copied, setCopied] = useState(false)
  const copyText = `${variant.headline}\n\n${variant.primary_text}\n\nCTA: ${variant.cta}`

  const handleCopy = async () => {
    await navigator.clipboard.writeText(copyText)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="bg-gray-800 border border-gray-700 rounded-lg p-5">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-medium text-indigo-400 bg-indigo-900/50 px-2 py-1 rounded">{variant.platform}</span>
        <span className="text-xs text-gray-500">Variant {variant.variant_label}</span>
      </div>
      <h3 className="text-white font-semibold mb-2">{variant.headline}</h3>
      <p className="text-gray-300 text-sm mb-3 whitespace-pre-wrap">{variant.primary_text}</p>
      <div className="flex items-center justify-between">
        <span className="bg-green-900/50 text-green-400 text-xs px-2 py-1 rounded">{variant.cta}</span>
        <button onClick={handleCopy} className="text-gray-400 hover:text-white transition-colors">
          {copied ? <Check className="w-4 h-4 text-green-500" /> : <Copy className="w-4 h-4" />}
        </button>
      </div>
    </div>
  )
}

export default function AdCopy() {
  const { runId } = useParams()
  const { data: assets, isLoading } = useQuery({
    queryKey: ['assets', runId],
    queryFn: () => getAssets(runId),
  })

  if (isLoading) return <div className="flex justify-center py-20"><Loader2 className="animate-spin w-8 h-8 text-indigo-500" /></div>
  const variants = assets?.ad_copy?.variants || []
  if (!variants.length) return <p className="text-gray-400 text-center py-20">No ad copy generated yet</p>

  const platforms = [...new Set(variants.map(v => v.platform))]

  return (
    <div className="mt-6">
      <h2 className="text-xl font-bold text-white mb-6">Ad Copy Variants</h2>
      {platforms.map(platform => (
        <div key={platform} className="mb-8">
          <h3 className="text-lg font-medium text-gray-300 mb-3">{platform}</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {variants.filter(v => v.platform === platform).map((v, i) => (
              <VariantCard key={i} variant={v} />
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}

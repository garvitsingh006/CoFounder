import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { startRun } from '../api'
import { Rocket } from 'lucide-react'

const schema = z.object({
  niche: z.string().min(3, 'Enter at least 3 characters'),
  target_audience: z.string().optional(),
})

export default function NewRun() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(schema),
  })

  const onSubmit = async (data) => {
    setLoading(true)
    setError(null)
    try {
      const run = await startRun(data.niche, data.target_audience)
      navigate(`/run/${run.id}`)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-xl mx-auto mt-20">
      <div className="text-center mb-10">
        <Rocket className="w-12 h-12 text-indigo-500 mx-auto mb-4" />
        <h1 className="text-3xl font-bold text-white">Start a Business</h1>
        <p className="text-gray-400 mt-2">Describe your niche and let the agents build your business assets</p>
      </div>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6 bg-gray-900 border border-gray-800 rounded-xl p-8">
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-1">Business Idea / Niche *</label>
          <input
            {...register('niche')}
            placeholder="e.g. AI-powered personal fitness coaching for remote workers"
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          {errors.niche && <p className="text-red-400 text-sm mt-1">{errors.niche.message}</p>}
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-1">Target Audience</label>
          <input
            {...register('target_audience')}
            placeholder="e.g. 25-40 year old professionals working from home"
            className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        {error && <p className="text-red-400 text-sm">{error}</p>}
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-800 text-white font-medium py-3 rounded-lg transition-colors"
        >
          {loading ? 'Launching agents...' : 'Build My Business'}
        </button>
      </form>
    </div>
  )
}

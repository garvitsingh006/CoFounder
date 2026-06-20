import { Routes, Route, Link, useLocation } from 'react-router-dom'
import NewRun from './pages/NewRun'
import RunDashboard from './pages/RunDashboard'
import LandingPreview from './pages/LandingPreview'
import AdCopy from './pages/AdCopy'
import ContentCalendar from './pages/ContentCalendar'
import Competitors from './pages/Competitors'
import TractionDashboard from './pages/TractionDashboard'

const nav = [
  { to: '/', label: 'New Run' },
]

function Layout({ children }) {
  const location = useLocation()
  const runId = location.pathname.split('/').filter(Boolean)[1]

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      <nav className="border-b border-gray-800 bg-gray-900/80 backdrop-blur sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 h-14 flex items-center gap-6">
          <Link to="/" className="font-bold text-lg text-white">CoFounder</Link>
          {runId ? (
            <div className="flex gap-4 text-sm">
              <Link to={`/run/${runId}`} className="text-gray-400 hover:text-white">Status</Link>
              <Link to={`/run/${runId}/landing`} className="text-gray-400 hover:text-white">Landing</Link>
              <Link to={`/run/${runId}/ads`} className="text-gray-400 hover:text-white">Ad Copy</Link>
              <Link to={`/run/${runId}/calendar`} className="text-gray-400 hover:text-white">Calendar</Link>
              <Link to={`/run/${runId}/competitors`} className="text-gray-400 hover:text-white">Competitors</Link>
              <Link to={`/run/${runId}/traction`} className="text-gray-400 hover:text-white">Traction</Link>
            </div>
          ) : (
            nav.map(n => (
              <Link key={n.to} to={n.to} className="text-sm text-gray-400 hover:text-white">{n.label}</Link>
            ))
          )}
        </div>
      </nav>
      <main className="max-w-7xl mx-auto px-4 py-8">{children}</main>
    </div>
  )
}

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<NewRun />} />
        <Route path="/run/:runId" element={<RunDashboard />} />
        <Route path="/run/:runId/landing" element={<LandingPreview />} />
        <Route path="/run/:runId/ads" element={<AdCopy />} />
        <Route path="/run/:runId/calendar" element={<ContentCalendar />} />
        <Route path="/run/:runId/competitors" element={<Competitors />} />
        <Route path="/run/:runId/traction" element={<TractionDashboard />} />
      </Routes>
    </Layout>
  )
}

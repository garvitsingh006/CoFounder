const API_BASE = '/runs';

export async function startRun(niche, targetAudience) {
  const res = await fetch(API_BASE, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ niche, target_audience: targetAudience || null }),
  });
  if (!res.ok) throw new Error('Failed to start run');
  return res.json();
}

export async function getRun(runId) {
  const res = await fetch(`${API_BASE}/${runId}`);
  if (!res.ok) throw new Error('Run not found');
  return res.json();
}

export async function getAssets(runId) {
  const res = await fetch(`${API_BASE}/${runId}/assets`);
  if (!res.ok) throw new Error('Assets not found');
  return res.json();
}

export async function logTraction(runId, data) {
  const res = await fetch(`${API_BASE}/${runId}/traction`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error('Failed to log traction');
  return res.json();
}

export async function getTraction(runId) {
  const res = await fetch(`${API_BASE}/${runId}/traction`);
  if (!res.ok) throw new Error('Traction not found');
  return res.json();
}

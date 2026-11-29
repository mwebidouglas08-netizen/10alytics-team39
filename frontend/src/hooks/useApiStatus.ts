import { useEffect, useState } from 'react'
import { api } from '../api/client'
export function useApiStatus() {
  const [status, setStatus] = useState<'checking'|'online'|'offline'>('checking')
  useEffect(() => { let live = true; api.health().then(() => live && setStatus('online')).catch(() => live && setStatus('offline')); return () => { live = false } }, [])
  return status
}

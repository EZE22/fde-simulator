import { useEffect, useState } from 'react'

import { checkHealth } from './checkHealth.ts'

type Health = 'checking' | 'ok' | 'failed'

const MESSAGES: Record<Health, string> = {
  checking: 'Checking...',
  ok: 'ok',
  failed: "We can't reach the server. Please try again in a minute.",
}

/** The page a student sees first. */
export function App() {
  const [health, setHealth] = useState<Health>('checking')

  useEffect(() => {
    void checkHealth().then((isOk) => {
      setHealth(isOk ? 'ok' : 'failed')
    })
  }, [])

  return (
    <>
      <h1>FDE Simulator</h1>
      <p role="status">{MESSAGES[health]}</p>
    </>
  )
}

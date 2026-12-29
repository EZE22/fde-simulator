const TIME_LIMIT_MS = 5000

/** Ask the back end if it's running. Any problem counts as "no". */
export async function checkHealth(): Promise<boolean> {
  const controller = new AbortController()
  const timer = setTimeout(() => {
    controller.abort()
  }, TIME_LIMIT_MS)

  try {
    const response = await fetch('/health', { signal: controller.signal })
    const body: unknown = await response.json()
    return response.ok && isHealthy(body)
  } catch {
    return false
  } finally {
    clearTimeout(timer)
  }
}

/** Check the answer itself, because types don't exist when the page runs. */
function isHealthy(body: unknown): boolean {
  return (
    typeof body === 'object' &&
    body !== null &&
    'status' in body &&
    body.status === 'ok'
  )
}

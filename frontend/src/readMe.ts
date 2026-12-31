import type { User } from 'firebase/auth'

const TIME_LIMIT_MS = 5000

export type Person = { email: string; role: 'student' | 'trainer' }

/** Ask the back end who this is. Only the back end decides who gets in. */
export async function readMe(
  user: User,
): Promise<Person | 'not-invited' | 'failed'> {
  try {
    const token = await user.getIdToken()
    const response = await fetch('/api/me', {
      headers: { Authorization: `Bearer ${token}` },
      signal: AbortSignal.timeout(TIME_LIMIT_MS),
    })
    if (response.status === 403) {
      return 'not-invited'
    }
    const body: unknown = await response.json()
    return response.ok && isPerson(body) ? body : 'failed'
  } catch {
    return 'failed'
  }
}

/** Check the answer itself, because types don't exist when the page runs. */
function isPerson(body: unknown): body is Person {
  return (
    typeof body === 'object' &&
    body !== null &&
    'email' in body &&
    typeof body.email === 'string' &&
    'role' in body &&
    (body.role === 'student' || body.role === 'trainer')
  )
}

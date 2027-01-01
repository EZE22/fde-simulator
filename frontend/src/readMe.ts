import { callApi } from './callApi.ts'

export type Role = 'student' | 'trainer'
export type Person = { email: string; role: Role }

/** Ask the back end who this is. Only the back end decides who gets in. */
export async function readMe(): Promise<
  Person | 'ended' | 'not-invited' | 'failed'
> {
  try {
    const response = await callApi('/api/me')
    if (response.status === 401) {
      return 'ended'
    }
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
export function isPerson(body: unknown): body is Person {
  return (
    typeof body === 'object' &&
    body !== null &&
    'email' in body &&
    typeof body.email === 'string' &&
    'role' in body &&
    (body.role === 'student' || body.role === 'trainer')
  )
}

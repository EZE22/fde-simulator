import { callApi } from './callApi.ts'
import { isPerson, type Person, type Role } from './readMe.ts'

export type Invite = Person & { id: string; invited_at: string }

const FAILED = "That didn't work. Please try again in a minute."

/** Get everyone on the list, or null if something went wrong. */
export async function loadInvites(): Promise<Invite[] | null> {
  try {
    const response = await callApi('/api/invites')
    const body: unknown = await response.json()
    return Array.isArray(body) && body.every(isInvite) ? body : null
  } catch {
    return null
  }
}

/** Invite someone, and return a message for the trainer. */
export async function addInvite(email: string, role: Role): Promise<string> {
  const status = await send('/api/invites', 'POST', { email, role })
  switch (status) {
    case 204:
      return `Added ${email}. Now create their account in the Firebase console.`
    case 409:
      return `${email} is already on the list.`
    case 422:
      return `${email} doesn't look like an email address.`
    default:
      return FAILED
  }
}

/** Remove someone, and return a message for the trainer. */
export async function removeInvite({ id, email }: Invite): Promise<string> {
  const status = await send(`/api/invites/${id}`, 'DELETE')
  return status === 204
    ? `Removed ${email}. Now delete their account in the Firebase console.`
    : FAILED
}

/** Return the answer's status, or 0 if there was no answer. */
async function send(
  path: string,
  method: string,
  body?: unknown,
): Promise<number> {
  try {
    return (await callApi(path, method, body)).status
  } catch {
    return 0
  }
}

function isInvite(body: unknown): body is Invite {
  return (
    isPerson(body) &&
    'id' in body &&
    typeof body.id === 'string' &&
    'invited_at' in body &&
    typeof body.invited_at === 'string'
  )
}

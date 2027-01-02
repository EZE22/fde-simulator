import { callApi } from './callApi.ts'

const FIELDS = [
  'customer_name',
  'job_title',
  'company',
  'about_business',
  'request',
] as const

export type Brief = Record<(typeof FIELDS)[number], string>

/** Get the customer's brief, or say why we can't. */
export async function loadBrief(): Promise<
  Brief | 'ended' | 'not-invited' | 'failed'
> {
  try {
    const response = await callApi('/api/brief')
    if (response.status === 401) {
      return 'ended'
    }
    if (response.status === 403) {
      return 'not-invited'
    }
    const body: unknown = await response.json()
    return response.ok && isBrief(body) ? body : 'failed'
  } catch {
    return 'failed'
  }
}

/** Check the answer itself, because types don't exist when the page runs. */
function isBrief(body: unknown): body is Brief {
  return (
    typeof body === 'object' &&
    body !== null &&
    FIELDS.every(
      (field) => typeof (body as Record<string, unknown>)[field] === 'string',
    )
  )
}

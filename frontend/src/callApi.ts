import { auth } from './firebase.ts'

const TIME_LIMIT_MS = 5000

/** Send a request to our back end, with proof of who is asking. */
export async function callApi(
  path: string,
  method = 'GET',
  body?: unknown,
): Promise<Response> {
  const token = (await auth.currentUser?.getIdToken()) ?? ''
  return fetch(path, {
    method,
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(TIME_LIMIT_MS),
  })
}

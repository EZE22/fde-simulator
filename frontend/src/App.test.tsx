import { act, fireEvent, render, screen } from '@testing-library/react'
import { FirebaseError } from 'firebase/app'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'

import { App } from './App.tsx'

type FakeUser = { getIdToken: () => Promise<string> }

/** Stands in for Firebase, so no test contacts the real one. */
const firebase = vi.hoisted(() => ({
  auth: { currentUser: null as FakeUser | null },
  tellPage: vi.fn<(user: FakeUser | null) => void>(),
  signIn: vi.fn(),
  sendReset: vi.fn(),
}))

vi.mock('firebase/auth', () => ({
  browserSessionPersistence: 'session',
  initializeAuth: () => firebase.auth,
  onAuthStateChanged: (_auth: unknown, listener: typeof firebase.tellPage) => {
    firebase.tellPage = listener
    return () => {}
  },
  signInWithEmailAndPassword: firebase.signIn,
  sendPasswordResetEmail: firebase.sendReset,
  signOut: () => {
    changeUser(null)
  },
}))

const USER = { getIdToken: () => Promise.resolve('made-up-token') }
const STUDENT = { email: 'ana@example.com', role: 'student' }

/** Change who is signed in, the way Firebase does. */
function changeUser(user: FakeUser | null) {
  firebase.auth.currentUser = user
  act(() => {
    firebase.tellPage(user)
  })
}

/** Choose what our back end answers. */
function answerWith(body: unknown, status = 200) {
  vi.mocked(fetch).mockImplementation(() =>
    Promise.resolve(Response.json(body, { status })),
  )
}

function fillIn(email: string, password: string) {
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: email } })
  fireEvent.change(screen.getByLabelText('Password'), {
    target: { value: password },
  })
}

function click(name: string) {
  fireEvent.click(screen.getByRole('button', { name }))
}

beforeEach(() => {
  vi.stubGlobal('fetch', vi.fn())
  answerWith(STUDENT)
  firebase.signIn.mockReset()
  firebase.sendReset.mockReset()
  render(<App />)
})

afterEach(() => {
  vi.unstubAllGlobals()
})

test('shows that it is loading', () => {
  expect(screen.getByText('Loading...')).toBeInTheDocument()
})

test('shows the form when nobody is signed in', () => {
  changeUser(null)

  expect(screen.getByRole('button', { name: 'Sign in' })).toBeEnabled()
  expect(fetch).not.toHaveBeenCalled()
})

test('signs in and shows who it is', async () => {
  firebase.signIn.mockImplementation(() => {
    changeUser(USER)
    return Promise.resolve()
  })
  changeUser(null)

  fillIn('ana@example.com', 'made-up')
  click('Sign in')

  expect(
    await screen.findByText('Signed in as ana@example.com (student)'),
  ).toBeInTheDocument()
  expect(firebase.signIn).toHaveBeenCalledWith(
    firebase.auth,
    'ana@example.com',
    'made-up',
  )
  expect(fetch).toHaveBeenCalledWith(
    '/api/me',
    expect.objectContaining({
      headers: expect.objectContaining({
        Authorization: 'Bearer made-up-token',
      }) as unknown,
    }),
  )
})

test.each([
  ['invalid-credential', "That email and password don't match."],
  ['user-not-found', "That email and password don't match."],
  ['wrong-password', "That email and password don't match."],
  ['user-disabled', "That email and password don't match."],
  ['too-many-requests', 'Too many tries. Wait a few minutes.'],
  [
    'network-request-failed',
    "We can't reach the sign-in service. Check your connection.",
  ],
  [
    'internal-error',
    "We can't sign you in right now. Please try again in a minute.",
  ],
])('explains a failed sign-in: %s', async (code, message) => {
  firebase.signIn.mockRejectedValue(new FirebaseError(`auth/${code}`, ''))
  changeUser(null)

  fillIn('ana@example.com', 'made-up')
  click('Sign in')

  expect(await screen.findByText(message)).toBeInTheDocument()
  expect(screen.getByRole('button', { name: 'Sign in' })).toBeEnabled()
})

test.each(['', 'user-not-found', 'too-many-requests'])(
  'never shows if a reset email has an account: %s',
  async (code) => {
    if (code) {
      firebase.sendReset.mockRejectedValue(
        new FirebaseError(`auth/${code}`, ''),
      )
    }
    changeUser(null)

    fillIn('ana@example.com', '')
    click('Reset password')

    expect(
      await screen.findByText('If that email has an account, we sent a link.'),
    ).toBeInTheDocument()
    expect(firebase.sendReset).toHaveBeenCalledWith(
      firebase.auth,
      'ana@example.com',
    )
  },
)

test('says when a reset could not be sent', async () => {
  firebase.sendReset.mockRejectedValue(
    new FirebaseError('auth/network-request-failed', ''),
  )
  changeUser(null)

  fillIn('ana@example.com', '')
  click('Reset password')

  expect(await screen.findByText(/Check your connection/)).toBeInTheDocument()
})

test('asks for an email before a reset', () => {
  changeUser(null)

  click('Reset password')

  expect(screen.getByText('Type your email first.')).toBeInTheDocument()
  expect(firebase.sendReset).not.toHaveBeenCalled()
})

test('tells an uninvited person, and lets them sign out', async () => {
  answerWith({ detail: 'You are not on the invite list.' }, 403)
  changeUser(USER)

  expect(
    await screen.findByText("You're not on the invite list. Ask your trainer."),
  ).toBeInTheDocument()
  click('Sign out')

  expect(screen.getByRole('button', { name: 'Sign in' })).toBeInTheDocument()
})

test('asks for a new sign-in when the old one has ended', async () => {
  answerWith({ detail: 'Sign in again.' }, 401)
  changeUser(USER)

  expect(
    await screen.findByText('Your sign-in has ended. Please sign in again.'),
  ).toBeInTheDocument()
  click('Sign in again')

  expect(screen.getByLabelText('Password')).toBeInTheDocument()
})

test.each([
  ['an error', STUDENT, 503],
  ['an unknown role', { ...STUDENT, role: 'admin' }, 200],
  ['no email', { role: 'student' }, 200],
  ['nothing', null, 200],
])('can try again when the server sends %s', async (_name, body, status) => {
  answerWith(body, status)
  changeUser(USER)
  expect(
    await screen.findByText(
      "We can't reach the server. Please try again in a minute.",
    ),
  ).toBeInTheDocument()

  answerWith(STUDENT)
  click('Try again')

  expect(await screen.findByText(/Signed in as/)).toBeInTheDocument()
})

test('says when the server is down', async () => {
  vi.mocked(fetch).mockRejectedValue(new TypeError('Failed to fetch'))
  changeUser(USER)

  expect(await screen.findByText(/We can't reach the server/)).toBeVisible()
})

test('ignores an answer that arrives after signing out', async () => {
  const answer = vi.fn<(response: Response) => void>()
  vi.mocked(fetch).mockReturnValue(
    new Promise((resolve) => {
      answer.mockImplementation(resolve)
    }),
  )
  changeUser(USER)
  await vi.waitFor(() => {
    expect(fetch).toHaveBeenCalled()
  })
  changeUser(null)

  await act(async () => {
    answer(Response.json(STUDENT))
    await new Promise((resolve) => setTimeout(resolve, 0))
  })

  expect(screen.queryByText(/Signed in as/)).not.toBeInTheDocument()
  expect(screen.getByRole('button', { name: 'Sign in' })).toBeInTheDocument()
})

test.each([
  ['student', false],
  ['trainer', true],
])('shows a %s the right page', async (role, seesList) => {
  answerWith({ ...STUDENT, role })
  changeUser(USER)

  expect(await screen.findByText(/Signed in as/)).toBeInTheDocument()
  expect(screen.queryAllByText('Invite list')).toHaveLength(seesList ? 1 : 0)
})

test('asks a student to sign in again when the brief is refused', async () => {
  vi.mocked(fetch).mockImplementation((path) =>
    Promise.resolve(
      path === '/api/me'
        ? Response.json(STUDENT)
        : Response.json({ detail: 'Sign in again.' }, { status: 401 }),
    ),
  )
  changeUser(USER)

  expect(await screen.findByText(/Your sign-in has ended/)).toBeInTheDocument()
})

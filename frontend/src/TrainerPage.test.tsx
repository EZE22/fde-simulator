import { fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'

import { TrainerPage } from './TrainerPage.tsx'

vi.mock('./firebase.ts', () => ({
  auth: {
    currentUser: { getIdToken: () => Promise.resolve('made-up-token') },
  },
}))

const TRAINER = {
  id: '1',
  email: 'tia@example.com',
  role: 'trainer',
  invited_at: '2027-01-02T12:00:00Z',
}
const STUDENT = {
  ...TRAINER,
  id: '2',
  email: 'ana@example.com',
  role: 'student',
}

/** Stands in for our back end. */
function fakeServer(changeStatus: number, list: unknown) {
  vi.stubGlobal(
    'fetch',
    vi.fn((_path: string, { method }: RequestInit) =>
      Promise.resolve(
        method === 'GET'
          ? Response.json(list)
          : new Response(null, { status: changeStatus }),
      ),
    ),
  )
}

/** Open the page, and wait until it has the list. */
async function open() {
  render(<TrainerPage myEmail="tia@example.com" />)
  expect(screen.getByRole('button', { name: 'Add person' })).toBeDisabled()
  await vi.waitFor(() => {
    expect(screen.getByRole('button', { name: 'Add person' })).toBeEnabled()
  })
}

function add(email: string, role: string) {
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: email } })
  fireEvent.change(screen.getByLabelText('Role'), { target: { value: role } })
  fireEvent.click(screen.getByRole('button', { name: 'Add person' }))
}

beforeEach(() => {
  fakeServer(204, [STUDENT, TRAINER])
})

afterEach(() => {
  vi.unstubAllGlobals()
})

test('shows everyone, and says accounts are made separately', async () => {
  await open()

  expect(screen.getByText('ana@example.com')).toBeInTheDocument()
  expect(screen.getByText('tia@example.com')).toBeInTheDocument()
  expect(screen.getByText(/doesn't create their account/)).toBeInTheDocument()
})

test('has no remove button for yourself', async () => {
  await open()

  expect(
    screen.getByRole('button', { name: 'Remove ana@example.com' }),
  ).toBeInTheDocument()
  expect(
    screen.queryByRole('button', { name: 'Remove tia@example.com' }),
  ).not.toBeInTheDocument()
})

test.each(['student', 'trainer'])('adds a %s', async (role) => {
  await open()

  add('Ben@Example.com', role)

  expect(await screen.findByText(/Added ben@example.com/)).toBeInTheDocument()
  expect(fetch).toHaveBeenCalledWith(
    '/api/invites',
    expect.objectContaining({
      method: 'POST',
      body: JSON.stringify({ email: 'ben@example.com', role }),
    }),
  )
})

test.each([
  [409, 'ben@example.com is already on the list.'],
  [422, "ben@example.com doesn't look like an email address."],
  [503, "That didn't work. Please try again in a minute."],
])('explains a refused person: %s', async (status, message) => {
  fakeServer(status, [TRAINER])
  await open()

  add('ben@example.com', 'student')

  expect(await screen.findByText(message)).toBeInTheDocument()
})

test('removes someone after asking', async () => {
  const confirm = vi.fn(() => true)
  vi.stubGlobal('confirm', confirm)
  await open()

  fireEvent.click(
    screen.getByRole('button', { name: 'Remove ana@example.com' }),
  )

  expect(await screen.findByText(/Removed ana@example.com/)).toBeInTheDocument()
  expect(confirm).toHaveBeenCalledOnce()
  expect(fetch).toHaveBeenCalledWith(
    '/api/invites/2',
    expect.objectContaining({ method: 'DELETE' }),
  )
})

test('removes nobody when the trainer says no', async () => {
  vi.stubGlobal(
    'confirm',
    vi.fn(() => false),
  )
  await open()

  fireEvent.click(
    screen.getByRole('button', { name: 'Remove ana@example.com' }),
  )

  expect(fetch).toHaveBeenCalledOnce()
})

test.each([
  ['an error', { detail: 'Only trainers can do this.' }],
  ['a broken list', [{ email: 'ana@example.com' }]],
])('says when the list is %s', async (_name, list) => {
  fakeServer(204, list)
  await open()

  expect(screen.getByText(/We can't load the list/)).toBeInTheDocument()
})

test('says when the server is down', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn(() => Promise.reject(new TypeError('Failed to fetch'))),
  )
  await open()
  expect(screen.getByText(/We can't load the list/)).toBeInTheDocument()

  add('ben@example.com', 'student')

  expect(await screen.findByText(/That didn't work/)).toBeInTheDocument()
})

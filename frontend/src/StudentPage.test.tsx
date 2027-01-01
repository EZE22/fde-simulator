import { fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'

import { StudentPage } from './StudentPage.tsx'

vi.mock('./firebase.ts', () => ({
  auth: {
    currentUser: { getIdToken: () => Promise.resolve('made-up-token') },
  },
}))

const BRIEF = {
  customer_name: 'Sam Rivera',
  job_title: 'Owner',
  company: "Sam's Bikes",
  about_business: 'We fix about 20 bikes a day.',
  request: 'I want a phone app.',
}

const onRefused = vi.fn()

/** Open the page with a made-up answer from our back end. */
function open(body: unknown, status = 200) {
  answerWith(body, status)
  return render(<StudentPage onRefused={onRefused} />)
}

function answerWith(body: unknown, status = 200) {
  vi.stubGlobal(
    'fetch',
    vi.fn(() => Promise.resolve(Response.json(body, { status }))),
  )
}

afterEach(() => {
  vi.unstubAllGlobals()
  onRefused.mockReset()
})

test('shows the brief', async () => {
  open(BRIEF)
  expect(screen.getByText('Loading...')).toBeInTheDocument()

  expect(await screen.findByText("Owner, Sam's Bikes")).toBeInTheDocument()
  expect(screen.getByText(BRIEF.about_business)).toBeInTheDocument()
  expect(screen.getByText(/I want a phone app/).tagName).toBe('BLOCKQUOTE')
  expect(screen.getByText(/Find out what the customer needs/)).toBeVisible()
  expect(screen.queryByText('Loading...')).not.toBeInTheDocument()
  expect(fetch).toHaveBeenCalledWith('/api/brief', expect.anything())
})

test('has headings in order, for people who use a screen reader', async () => {
  open(BRIEF)
  await screen.findByText('Sam Rivera')

  const headings = screen
    .getAllByRole('heading')
    .map(({ tagName, textContent }) => `${tagName} ${textContent}`)

  expect(headings).toEqual([
    'H2 Sam Rivera',
    "H3 What they're asking for",
    'H3 About the business',
    'H3 Your job',
  ])
})

test.each([
  ['an error', BRIEF, 503],
  ['a brief with a missing part', { ...BRIEF, request: undefined }, 200],
  ['nothing', null, 200],
])('can try again when the server sends %s', async (_name, body, status) => {
  open(body, status)
  expect(
    await screen.findByText(
      "We can't load the brief. Please try again in a minute.",
    ),
  ).toBeInTheDocument()

  answerWith(BRIEF)
  fireEvent.click(screen.getByRole('button', { name: 'Try again' }))

  expect(screen.getByText('Loading...')).toBeInTheDocument()
  expect(await screen.findByText('Sam Rivera')).toBeInTheDocument()
})

test('says when the server is down', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn(() => Promise.reject(new TypeError('Failed to fetch'))),
  )
  render(<StudentPage onRefused={onRefused} />)

  expect(await screen.findByText(/We can't load the brief/)).toBeVisible()
})

test.each([
  [401, 'ended'],
  [403, 'not-invited'],
])(
  'reports a refusal, because trying again will not help: %s',
  async (status, reason) => {
    open({ detail: 'No.' }, status)

    await vi.waitFor(() => {
      expect(onRefused).toHaveBeenCalledWith(reason)
    })
    expect(screen.queryByRole('button')).not.toBeInTheDocument()
  },
)

test('ignores a refusal that arrives after signing out', async () => {
  const answer = vi.fn<(response: Response) => void>()
  vi.stubGlobal(
    'fetch',
    vi.fn(
      () =>
        new Promise((resolve) => {
          answer.mockImplementation(resolve)
        }),
    ),
  )
  const { unmount } = render(<StudentPage onRefused={onRefused} />)
  await vi.waitFor(() => {
    expect(fetch).toHaveBeenCalled()
  })
  unmount()

  answer(Response.json({ detail: 'No.' }, { status: 401 }))
  await new Promise((resolve) => setTimeout(resolve, 0))

  expect(onRefused).not.toHaveBeenCalled()
})

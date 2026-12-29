import { act, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { App } from './App.tsx'

const FAILED = "We can't reach the server. Please try again in a minute."

/** Replace the real request, so no test needs a running server. */
function fakeFetch(answer: typeof fetch) {
  vi.stubGlobal('fetch', vi.fn(answer))
}

beforeEach(() => {
  // A request that never finishes keeps the page in its first state.
  fakeFetch(() => new Promise(() => {}))
})

afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

test('shows the app name', () => {
  render(<App />)

  expect(
    screen.getByRole('heading', { name: 'FDE Simulator' }),
  ).toBeInTheDocument()
})

test('shows that it is checking', () => {
  render(<App />)

  expect(screen.getByText('Checking...')).toBeInTheDocument()
})

test('shows ok when the server answers', async () => {
  fakeFetch(() => Promise.resolve(Response.json({ status: 'ok' })))

  render(<App />)

  expect(await screen.findByText('ok')).toBeInTheDocument()
  expect(fetch).toHaveBeenCalledWith('/health', expect.anything())
})

test('shows the failed message when the server is down', async () => {
  fakeFetch(() => Promise.reject(new TypeError('Failed to fetch')))

  render(<App />)

  expect(await screen.findByText(FAILED)).toBeInTheDocument()
})

test('shows the failed message on an error status', async () => {
  fakeFetch(() =>
    Promise.resolve(Response.json({ status: 'ok' }, { status: 502 })),
  )

  render(<App />)

  expect(await screen.findByText(FAILED)).toBeInTheDocument()
})

test.each([
  ['a different status', '{"status":"broken"}'],
  ['no status', '{}'],
  ['null', 'null'],
  ['a web page', '<!doctype html>'],
])('shows the failed message when the answer is %s', async (_name, body) => {
  fakeFetch(() => Promise.resolve(new Response(body)))

  render(<App />)

  expect(await screen.findByText(FAILED)).toBeInTheDocument()
})

test('gives up after 5 seconds', async () => {
  vi.useFakeTimers()
  fakeFetch(
    (_url, options) =>
      new Promise((_resolve, reject) => {
        options?.signal?.addEventListener('abort', () => {
          reject(new Error('Stopped waiting'))
        })
      }),
  )

  render(<App />)

  await act(() => vi.advanceTimersByTimeAsync(4999))
  expect(screen.getByText('Checking...')).toBeInTheDocument()
  await act(() => vi.advanceTimersByTimeAsync(1))
  expect(screen.getByText(FAILED)).toBeInTheDocument()
})

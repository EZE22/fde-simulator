import { onAuthStateChanged, signOut, type User } from 'firebase/auth'
import { useEffect, useState } from 'react'

import { auth } from './firebase.ts'
import { readMe, type Person } from './readMe.ts'
import { SignInPage } from './SignInPage.tsx'

type View = 'loading' | 'signed-out' | 'not-invited' | 'failed' | Person

/** Show the right screen for whoever is using the page. */
export function App() {
  const [view, setView] = useState<View>('loading')

  async function show(user: User | null) {
    if (!user) {
      setView('signed-out')
      return
    }
    setView('loading')
    const answer = await readMe(user)
    // They may have signed out while we waited for the answer.
    if (auth.currentUser === user) {
      setView(answer)
    }
  }

  useEffect(() => onAuthStateChanged(auth, (user) => void show(user)), [])

  return (
    <>
      <h1>FDE Simulator</h1>
      {view === 'loading' && <p role="status">Loading...</p>}
      {view === 'signed-out' && <SignInPage />}
      {view === 'not-invited' && (
        <p role="status">You're not on the invite list. Ask your trainer.</p>
      )}
      {view === 'failed' && (
        <>
          <p role="status">
            We can't reach the server. Please try again in a minute.
          </p>
          <button type="button" onClick={() => void show(auth.currentUser)}>
            Try again
          </button>{' '}
        </>
      )}
      {typeof view === 'object' && (
        <p>
          Signed in as {view.email} ({view.role})
        </p>
      )}
      {view !== 'loading' && view !== 'signed-out' && (
        <button type="button" onClick={() => void signOut(auth)}>
          Sign out
        </button>
      )}
    </>
  )
}

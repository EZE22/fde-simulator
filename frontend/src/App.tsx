import { onAuthStateChanged, signOut, type User } from 'firebase/auth'
import { useEffect, useState } from 'react'

import { auth } from './firebase.ts'
import { readMe, type Person } from './readMe.ts'
import { SignInPage } from './SignInPage.tsx'
import { TrainerPage } from './TrainerPage.tsx'

type View =
  'loading' | 'signed-out' | 'ended' | 'not-invited' | 'failed' | Person

/** Show the right screen for whoever is using the page. */
export function App() {
  const [view, setView] = useState<View>('loading')

  async function show(user: User | null) {
    if (!user) {
      setView('signed-out')
      return
    }
    setView('loading')
    const answer = await readMe()
    // They may have signed out while we waited for the answer.
    if (auth.currentUser === user) {
      setView(answer)
    }
  }

  useEffect(() => onAuthStateChanged(auth, (user) => void show(user)), [])

  const signOutButton = (
    <button type="button" className="quiet" onClick={() => void signOut(auth)}>
      Sign out
    </button>
  )

  if (typeof view === 'object') {
    return (
      <>
        <header className="bar">
          <h1>FDE Simulator</h1>
          <p>
            Signed in as {view.email} ({view.role})
          </p>
          {signOutButton}
        </header>
        <main className="content stack">
          {view.role === 'trainer' ? (
            <TrainerPage myEmail={view.email} />
          ) : (
            <>
              <h2>You're in</h2>
              <p className="hint">
                Your first customer brief will show up here.
              </p>
            </>
          )}
        </main>
      </>
    )
  }

  return (
    <div className="welcome">
      <header className="intro">
        <h1>FDE Simulator</h1>
        <p className="promise">
          Find out what the customer needs, not just what they ask for.
        </p>
        <p className="detail">
          Practice customer meetings with an AI customer, then get feedback on
          what you found and what you missed.
        </p>
      </header>
      <main className="panel">
        {view === 'loading' && <p role="status">Loading...</p>}
        {view === 'signed-out' && <SignInPage />}
        {view === 'ended' && (
          <div className="stack">
            <p role="status">Your sign-in has ended. Please sign in again.</p>
            <button type="button" onClick={() => void signOut(auth)}>
              Sign in again
            </button>
          </div>
        )}
        {view === 'not-invited' && (
          <div className="stack">
            <p role="status">
              You're not on the invite list. Ask your trainer.
            </p>
            {signOutButton}
          </div>
        )}
        {view === 'failed' && (
          <div className="stack">
            <p role="status">
              We can't reach the server. Please try again in a minute.
            </p>
            <button type="button" onClick={() => void show(auth.currentUser)}>
              Try again
            </button>
            {signOutButton}
          </div>
        )}
      </main>
    </div>
  )
}

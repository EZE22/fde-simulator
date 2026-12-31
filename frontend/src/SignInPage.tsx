import { useState } from 'react'

import { resetPassword, signIn } from './signIn.ts'

/** The form for people who aren't signed in. Trainers create the accounts. */
export function SignInPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')
  const [isBusy, setIsBusy] = useState(false)

  async function run(action: Promise<string>) {
    setIsBusy(true)
    setMessage('')
    setMessage(await action)
    setIsBusy(false)
  }

  return (
    <form
      className="stack"
      onSubmit={(event) => {
        event.preventDefault()
        void run(signIn(email, password))
      }}
    >
      <h2>Sign in</h2>
      <div className="field">
        <label htmlFor="email">Email</label>
        <input
          id="email"
          type="email"
          autoComplete="username"
          required
          value={email}
          onChange={(event) => {
            setEmail(event.target.value)
          }}
        />
      </div>
      <div className="field">
        <label htmlFor="password">Password</label>
        <input
          id="password"
          type="password"
          autoComplete="current-password"
          required
          value={password}
          onChange={(event) => {
            setPassword(event.target.value)
          }}
        />
      </div>
      <button type="submit" disabled={isBusy}>
        Sign in
      </button>
      <button
        type="button"
        className="quiet"
        disabled={isBusy}
        onClick={() => {
          if (email) {
            void run(resetPassword(email))
          } else {
            setMessage('Type your email first.')
          }
        }}
      >
        Reset password
      </button>
      <p role="status" className="message">
        {message}
      </p>
      <p className="hint">
        Accounts are by invitation. If you need one, ask your trainer.
      </p>
    </form>
  )
}

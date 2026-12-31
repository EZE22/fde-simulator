import { useEffect, useState } from 'react'

import { addInvite, loadInvites, removeInvite, type Invite } from './invites.ts'
import type { Role } from './readMe.ts'

const CONSOLE =
  'https://console.firebase.google.com/project/fde-simulator/authentication/users'

/** Let a trainer manage the invite list. The back end checks every request. */
export function TrainerPage({ myEmail }: { myEmail: string }) {
  const [invites, setInvites] = useState<Invite[] | null>([])
  const [email, setEmail] = useState('')
  const [role, setRole] = useState<Role>('student')
  const [message, setMessage] = useState('Loading...')
  const [isBusy, setIsBusy] = useState(true)

  useEffect(() => {
    void loadInvites().then((list) => {
      setInvites(list)
      setMessage('')
      setIsBusy(false)
    })
  }, [])

  async function run(action: Promise<string>) {
    setIsBusy(true)
    setMessage('')
    const answer = await action
    // The database has the truth, so ask it again instead of guessing.
    setInvites(await loadInvites())
    setMessage(answer)
    setIsBusy(false)
  }

  return (
    <>
      <h2>Invite list</h2>
      <p className="hint">
        Only people on this list can use the app. Adding someone here doesn't
        create their account. Do that in the{' '}
        <a href={CONSOLE} target="_blank" rel="noreferrer">
          Firebase console
        </a>
        .
      </p>
      <form
        className="row"
        onSubmit={(event) => {
          event.preventDefault()
          void run(addInvite(email.trim().toLowerCase(), role))
          setEmail('')
        }}
      >
        <div className="field">
          <label htmlFor="new-email">Email</label>
          <input
            id="new-email"
            type="email"
            autoComplete="off"
            required
            value={email}
            onChange={(event) => {
              setEmail(event.target.value)
            }}
          />
        </div>
        <div className="field">
          <label htmlFor="new-role">Role</label>
          <select
            id="new-role"
            value={role}
            onChange={(event) => {
              setRole(event.target.value === 'trainer' ? 'trainer' : 'student')
            }}
          >
            <option value="student">Student</option>
            <option value="trainer">Trainer</option>
          </select>
        </div>
        <button type="submit" disabled={isBusy}>
          Add person
        </button>
      </form>
      <p role="status" className="message">
        {message}
      </p>
      {invites === null ? (
        <p role="alert">
          We can't load the list. Refresh the page to try again.
        </p>
      ) : (
        <div className="table">
          <table>
            <thead>
              <tr>
                <th scope="col">Email</th>
                <th scope="col">Role</th>
                <th scope="col">Invited</th>
                <th scope="col">Remove</th>
              </tr>
            </thead>
            <tbody>
              {invites.map((invite) => (
                <tr key={invite.id}>
                  <td>{invite.email}</td>
                  <td>{invite.role === 'trainer' ? 'Trainer' : 'Student'}</td>
                  <td>{new Date(invite.invited_at).toLocaleDateString()}</td>
                  <td>
                    {invite.email === myEmail ? (
                      'This is you'
                    ) : (
                      <button
                        type="button"
                        className="quiet"
                        aria-label={`Remove ${invite.email}`}
                        disabled={isBusy}
                        onClick={() => {
                          if (
                            window.confirm(
                              `Remove ${invite.email}? They lose access right away.`,
                            )
                          ) {
                            void run(removeInvite(invite))
                          }
                        }}
                      >
                        Remove
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}

import { useEffect, useState } from 'react'

import { loadBrief, type Brief } from './brief.ts'

type Props = { onRefused: (reason: 'ended' | 'not-invited') => void }

/** Show a student the customer's brief. */
export function StudentPage({ onRefused }: Props) {
  const [brief, setBrief] = useState<Brief | 'loading' | 'failed'>('loading')
  const [tries, setTries] = useState(1)

  useEffect(() => {
    let isOpen = true
    void loadBrief().then((answer) => {
      // They may have signed out while we waited for the answer.
      if (!isOpen) {
        return
      }
      if (answer === 'ended' || answer === 'not-invited') {
        onRefused(answer)
      } else {
        setBrief(answer)
      }
    })
    return () => {
      isOpen = false
    }
  }, [tries, onRefused])

  if (brief === 'loading') {
    return (
      <p role="status" className="brief">
        Loading...
      </p>
    )
  }

  if (brief === 'failed') {
    return (
      <div className="brief">
        <p role="alert">
          We can't load the brief. Please try again in a minute.
        </p>
        <div>
          <button
            type="button"
            onClick={() => {
              setBrief('loading')
              setTries(tries + 1)
            }}
          >
            Try again
          </button>
        </div>
      </div>
    )
  }

  return (
    <article className="brief">
      <header className="customer">
        {/* Only a picture, and the name is right beside it. */}
        <span className="avatar" aria-hidden="true">
          {brief.customer_name.charAt(0)}
        </span>
        <div>
          <h2>{brief.customer_name}</h2>
          <p>
            {brief.job_title}, {brief.company}
          </p>
        </div>
      </header>
      <section className="request">
        <h3>What they're asking for</h3>
        <blockquote>“{brief.request}”</blockquote>
      </section>
      <section>
        <h3>About the business</h3>
        <p>{brief.about_business}</p>
      </section>
      <section className="job">
        <h3>Your job</h3>
        <p>Find out what the customer needs, not just what they ask for.</p>
      </section>
    </article>
  )
}

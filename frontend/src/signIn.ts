import { FirebaseError } from 'firebase/app'
import {
  sendPasswordResetEmail,
  signInWithEmailAndPassword,
} from 'firebase/auth'

import { auth } from './firebase.ts'

const OFFLINE = "We can't reach the sign-in service. Check your connection."
const RESET_SENT = 'If that email has an account, we sent a link.'

// One message for all of these, so nobody can find out who has an account.
const WRONG = "That email and password don't match."
const SIGN_IN_ERRORS: Record<string, string> = {
  'auth/invalid-credential': WRONG,
  'auth/invalid-email': WRONG,
  'auth/user-disabled': WRONG,
  'auth/user-not-found': WRONG,
  'auth/wrong-password': WRONG,
  'auth/too-many-requests': 'Too many tries. Wait a few minutes.',
  'auth/network-request-failed': OFFLINE,
}

/** Sign in, and return a message for the person if it didn't work. */
export async function signIn(email: string, password: string): Promise<string> {
  try {
    await signInWithEmailAndPassword(auth, email, password)
    return ''
  } catch (error) {
    return (
      SIGN_IN_ERRORS[readCode(error)] ??
      "We can't sign you in right now. Please try again in a minute."
    )
  }
}

/** Ask Firebase to email a reset link, and return a message for the person. */
export async function resetPassword(email: string): Promise<string> {
  try {
    await sendPasswordResetEmail(auth, email)
  } catch (error) {
    if (readCode(error) === 'auth/network-request-failed') {
      return OFFLINE
    }
    // Any other problem could show whether the email has an account.
  }
  return RESET_SENT
}

function readCode(error: unknown): string {
  return error instanceof FirebaseError ? error.code : ''
}

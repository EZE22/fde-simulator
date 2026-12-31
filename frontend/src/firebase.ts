import { initializeApp } from 'firebase/app'
import { browserSessionPersistence, initializeAuth } from 'firebase/auth'

// Not a secret. Every visitor's browser gets this key, and it only works for
// Firebase. The back end is what decides who gets in.
const app = initializeApp({ apiKey: 'AIzaSyDRmSYq_0-_IGYe0bjsTc_5n4WvYc2py6E' })

// Closing the tab signs the person out, in case they share the computer.
export const auth = initializeAuth(app, {
  persistence: browserSessionPersistence,
})

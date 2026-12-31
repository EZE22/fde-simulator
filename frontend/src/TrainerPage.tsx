/** Let a trainer manage the invite list. The back end checks every request. */
export function TrainerPage({ myEmail }: { myEmail: string }) {
  return <p>{myEmail}</p>
}

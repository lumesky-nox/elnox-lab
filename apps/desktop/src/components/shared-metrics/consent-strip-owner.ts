import { useStore } from '@nanostores/react'
import { atom } from 'nanostores'
import { useEffect, useId } from 'react'

const $claim = atom<null | string>(null)

function claimOwner(id: string) {
  if ($claim.get() === null) $claim.set(id)
}

function releaseOwner(id: string) {
  if ($claim.get() === id) $claim.set(null)
}

/**
 * Which mounted composer gets to paint the strip. Several can be on screen at
 * once (split zones, a popout mid-dock); the first to mount claims it and the
 * rest report false, so one pending notice never paints N times. The CALLER
 * asks, so a non-owning stack adds no empty row to its card.
 */
export function useConsentStripOwner(): boolean {
  const id = useId()
  const claim = useStore($claim)

  useEffect(() => {
    claimOwner(id)

    return () => releaseOwner(id)
  }, [id])

  // When the owner unmounts it releases the claim; a composer still mounted takes it over,
  // so the notice does not vanish until some later mount.
  useEffect(() => {
    if (claim === null) {
      claimOwner(id)
    }
  }, [claim, id])

  return claim === id
}

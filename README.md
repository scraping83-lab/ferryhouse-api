# Ferryhouse Booking API

Ferryhouse runs ferries across the Harrow Sound. Three partner apps book
sailings through this API: Tidewatch (timetables), Deckline (crew
scheduling) and Nightferry (overnight cabins). The contract between
Ferryhouse and the partners is `openapi.yaml`; the docs are published
from it with Redoc on the project's GitHub Pages site.

## The October incident

On 14 October a patch release renamed `Booking.passenger_name` to
`passengerName`. The change passed review because the spec still parsed
and the docs still built, and it shipped as version 1.1.3. Tidewatch read
`passenger_name` from every booking response; the field was gone, so every
booking page in the app rendered blank. Nobody noticed for six hours
because nothing in CI looked at the contract.

## The rule

A spec change merges only when it is backward compatible: no removed
paths, no removed or renamed properties, no type changes, and no newly
required request fields. `scripts/check_contract.py` compares
`openapi.yaml` against the base revision and fails the build naming every
breaking change, and the docs are republished from every merge so the
published contract never drifts from `main`.

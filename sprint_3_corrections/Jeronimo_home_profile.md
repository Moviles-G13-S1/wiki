# Jerónimo: Home / Profile concurrency and authentication connectivity

This records the existing Flutter corrections referenced in Sprint 4; it is
separate from the new [Home/Profile rebuild optimization](../sprint_4/profiling/jeronimo/README.md).

The additional [Edit Profile draft files](Jeronimo_profile_drafts.md) complete
Jerónimo's Sprint 3 local storage contribution. That page also identifies Home's
ongoing Stream subscriptions as the distinct concurrency strategy; they were
already integrated in Flutter PR #31 and are not a newly added isolate.

## Independent asynchronous reads

Home owns separate profile and wishlist `LiveSection` subscriptions, with
independent loading, errors and retries. Profile starts its profile stream and
city-catalog Future concurrently, so cities do not wait for the profile to
arrive. Each section retains previous data on failure. Screen controllers own
cancellation, ignore superseded results, and initialize once per mounted screen.

This is asynchronous I/O concurrency through Futures and Streams, not an isolate
or CPU-parallel calculation. The [implementation contract](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/a7e2ab5861519dc6103bea5dabedd94d95c7afe8/docs/home-profile-concurrency.md)
includes controlled-stream tests and the remaining device demonstration.

## Eventual connectivity

Home/Profile preserve emitted data and show cache, pending-write and offline
states. Failed reads can restart after transport recovery; city/profile retries
remain independent. Login, registration and password changes retain form inputs
on connection failure and require an explicit retry, without automatically
resubmitting credentials. New authentication requires internet; a restored
session can access available local data.

Edit-profile saves distinguish offline rejection from an already submitted
write awaiting acknowledgement. Inputs are retained and success is shown only
after acknowledgement. Passwords are not persisted. See the
[connectivity contract](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/a7e2ab5861519dc6103bea5dabedd94d95c7afe8/docs/home-profile-auth-connectivity.md).

Controlled streams, connectivity states and Futures test the behavior. Physical
iPhone persistence, airplane-mode recovery and real Firebase acknowledgement
remain distinct from these automated checks; no new device evidence is claimed.

# Jerónimo: local Profile drafts in files and Home Stream concurrency

This completes the missing **Sprint 3 local storage** contribution in the
Flutter Profile flow. It is separate from Sprint 4's Monthly Spending SQLite
snapshot and from the profile photo cache.

| Sprint 3 strategy | Jerónimo's implementation |
|---|---|
| Local storage | App-private JSON files for unsent Edit Profile drafts (`path_provider` + `dart:io`) |
| Concurrency | Independent, ongoing profile and wishlist Streams in Home (`HomeController` / `LiveSection`), already integrated in [Flutter PR #31](https://github.com/Moviles-G13-S1/whynot-front-flutter/pull/31) |

These differ from the teammates' listed Sprint 3 strategies of SQLite local
storage and Futures. This distinction is scoped to Sprint 3: Santiago also uses
files for Stores preferences in Sprint 4, a different feature/deliverable.

## Local storage: what the user sees

1. Open **Profile → Edit Profile**, make a change and wait for **Draft saved on
   this device**. This confirms only local storage, not a remote profile update.
2. Leave and reopen the form: **Unsaved draft restored** explains that the
   retained values still require review and an explicit save.
3. **Discard draft** removes it and restores the profile values loaded at entry.
4. Offline rejection or an unconfirmed save retains the draft. After Firebase
   acknowledges an update, the draft is removed. Reconnection never submits it
   automatically. Production sign-out also attempts to clear the owner's copy.

The existing profile must be available from cache or server before restoring
the editable fields. A draft cannot authenticate a session, supply the full
profile, or bypass existing input/server validation.

## Persistence and isolation

`FileProfileDraftStore` stores one JSON document per owner under
`profile_drafts/` in the application documents directory. The versioned payload
contains the UID and editable name, age text, gender, category ID, city ID and
city text. Email, passwords, tokens and photos are not stored in the draft.

Incomplete input is retained, but oversized, malformed, unsupported-version and
wrong-owner payloads are rejected when loading. UID filenames use lowercase hex
to avoid path traversal and case-insensitive collisions. Temporary-file writes
and serialized operations prevent an older save from replacing a later clear.
I/O failures leave the form usable and show local-draft status.

For browser review only, an account-scoped localStorage adapter implements the
same JSON contract. The native mobile strategy remains files; it does not use
SQLite or SharedPreferences. No Firestore rules, backend modules or existing
database schemas are changed.

## Concurrency: ongoing Streams, not extra one-shot requests

Home starts the profile and wishlist subscriptions without waiting for either
to complete. The first source to emit can render while the other is loading;
later emissions keep updating their own sections. A failure can be retried
without restarting the successful subscription. Disposal cancels subscriptions
and generation guards ignore superseded results.

This is asynchronous concurrency on Dart's event loop, not CPU parallelism.
It is not implemented by wrapping a one-shot Future in a Stream. Profile's
separate city-catalog Future remains part of its existing loading flow; the
distinct strategy claimed here is **Home's live Stream subscriptions**.

See [Home/Profile concurrency and connectivity](Jeronimo_home_profile.md) and
the [source contract](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/feature/sprint3-profile-draft-files/docs/profile-draft-files.md).

## Evidence and review

- Native temporary-file tests verify persistence after store recreation, account
  isolation, collision-safe filenames, write/clear ordering and malformed data.
- Form tests verify leaving/reopening, draft restoration/discard, offline save
  rejection and cleanup only after acknowledgement.
- Existing controlled-stream tests verify independent starts and emissions,
  isolated errors/retries and cancellation in Home/Profile.
- Full Flutter suite: **263 tests pass**; analysis reports no issues. The web
  adapter is included in the successful normal Flutter Web build.
- These automated checks do not claim an installed iPhone restart/airplane-mode
  recording. Native storage and browser storage are explicitly distinguished.

To review, edit without saving, wait for the local confirmation, reopen, discard,
then repeat while offline. Confirm that Firebase changes only after an explicit
successful Save, and that switching accounts never displays another draft.

# Biometric unlock – Kotlin (Sprint 4 additional feature)

Android counterpart of the Flutter Face ID feature: a saved session can be unlocked with face or fingerprint through Android's `BiometricPrompt` (`androidx.biometric`).

| Component | Technology |
|---|---|
| Native device capability | Face or fingerprint (`BIOMETRIC_WEAK`) |
| Android library | `androidx.biometric` 1.1.0 |
| Stored preference | DataStore Preferences, one key per uid |

## What the user sees

- After logging in or creating an account, a dialog offers **Biometric unlock**; when it is already on, it asks whether to keep it.
- With a saved session and unlock on, the app opens on **Unlock WhyNot** and asks for face or fingerprint before showing any data.
- **Log in with password** signs out and opens the login screen.
- Back closes the app instead of skipping the lock.

## Implementation

- [`BiometricController`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/controller/BiometricController.kt) keeps the per-account choice and whether the current app run is already unlocked.
- The view shows the system prompt ([`BiometricPrompt.kt`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/components/BiometricPrompt.kt)) with `BIOMETRIC_WEAK`, since face unlock on most Android phones is certified as weak.
- `MainActivity` extends `FragmentActivity`, required by the prompt.
- The offer ([`BiometricOffer.kt`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/screens/auth/BiometricOffer.kt)) lives above the navigation graph, so it survives the move from Login to Home.

## Local storage and security

Only the opt-in choice is stored, in DataStore Preferences ([`BiometricPreferenceStore`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/BiometricPreferenceStore.kt)), one key per uid. No password or token is stored; Firebase keeps the session.

## Verification

- [`BiometricControllerTest`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/test/java/com/example/whynotkotlin/controller/BiometricControllerTest.kt) (4 tests).
- Tested on the Samsung Galaxy A35: activation, unlock, cancel and retry, Back, and log in with password.


- [`BiometricControllerTest`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/test/java/com/example/whynotkotlin/controller/BiometricControllerTest.kt) (4 tests).
- Tested on the Samsung Galaxy A35: activation, unlock, cancel and retry, Back, and log in with password.

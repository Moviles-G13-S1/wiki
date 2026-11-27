# Juliana: Face ID Authentication (Sprint 4 additional feature)

Juliana implemented optional Face ID authentication for Flutter on iOS.

The feature allows users with an existing Firebase Authentication session to unlock WhyNot using their device's biometric authentication instead of repeatedly entering their credentials.

See [Flutter PR #49](https://github.com/Moviles-G13-S1/whynot-front-flutter/pull/49), merged into master.

| Component | Technology |
|---|---|
| Native device capability | Face ID |
| Flutter library | local_auth |
| Account authentication | Firebase Authentication |
| Local storage | SharedPreferences |
| Supported platform | iOS devices with available Face ID |

## What the user sees

- After successfully logging in or creating an account, eligible users are offered the option to enable Face ID.
- Users can decline without affecting normal account access.
- When reopening the application with Face ID enabled and an existing Firebase session, the biometric unlock screen is displayed.
- Users can retry Face ID if authentication fails.
- Users can choose to log in with their password instead.
- Users can disable Face ID through the authentication offer.

### Visual evidence

| Face ID activation | Face ID unlock |
|---|---|
| ![Face ID offer](evidence/juliana_face_id/01_face_id_offer.PNG) | ![Face ID unlock](evidence/juliana_face_id/02_face_id_unlock.PNG) |

## Implementation

| File | Responsibility |
|---|---|
| `lib/controllers/face_id_controller.dart` | Biometric availability, authentication and account-specific preferences |
| `lib/views/widgets/face_id_offer.dart` | Optional Face ID activation or deactivation dialog |
| `lib/views/screens/face_id_unlock_screen.dart` | Startup authentication gate and password fallback |
| `lib/views/screens/login_screen.dart` | Face ID offer following successful login |
| `lib/views/screens/create_account_screen.dart` | Face ID offer following successful registration |
| `lib/app/whynot_app.dart` | Startup navigation |
| `lib/app/app_routes.dart` | Face ID unlock route |
| `lib/app/app_dependencies.dart` | Face ID dependency registration |
| `ios/Runner/Info.plist` | iOS Face ID permission description |
| `pubspec.yaml` | local_auth dependency |

## Native authentication

The [FaceIdController](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/controllers/face_id_controller.dart) uses the local_auth Flutter plugin to communicate with the device's native biometric authentication system.

The controller checks whether:

- The application is running on iOS.
- Face ID is available on the device.
- Face ID has been enabled for the authenticated account.

WhyNot does not perform facial recognition itself.

The operating system performs biometric authentication and returns the authentication result to the application.

## Local storage and security

SharedPreferencesAsync stores whether Face ID is enabled for each account.

The preference is associated with the user's UID.

The application does not store facial images, biometric templates, passwords or biometric credentials as part of this implementation.

Face ID is a local unlock mechanism for an existing Firebase Authentication session, not a replacement for Firebase Authentication.

When the user chooses password authentication instead, the existing session is terminated and the application returns to the login screen.

Administrative access still requires validation through the existing admin access controller.

## Eventual connectivity

| Situation | Application behavior |
|---|---|
| Existing session and Face ID enabled | Local biometric authentication is requested |
| Offline with an existing session | Successful Face ID can unlock the regular offline-capable Home screen |
| Administrative access cannot be verified | Regular user access is used instead of assuming administrative privileges |
| No existing session | The login screen is displayed |
| Face ID unavailable | Normal password authentication remains available |
| Face ID authentication fails | A retry option and password fallback are displayed |
| User declines Face ID | Normal authentication continues |

## Verification and limits

Face ID was manually tested on a physical iPhone 14.

The implementation supports login, registration, optional biometric activation and subsequent application unlocking.

The Flutter implementation passed static analysis and was integrated into the application before the final suite of 241 tests.

Face ID is currently restricted to supported iOS devices.

It protects application startup when an existing session is available. It is not a continuous biometric authentication mechanism.

Android biometric mirror verification is pending.
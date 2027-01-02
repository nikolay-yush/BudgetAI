# Feature: Auth

## 🎯 Short overview

Provides secure authentication, authorization support, and session management for BudgetAI.

**What problems it solves:**
- Protects user accounts against unauthorized access.
- Provides secure registration, login, email verification, and password recovery.
- Manages authentication sessions across multiple devices.
- Prevents refresh token theft and replay through rotation and reuse detection.
- Supports account bans, session revocation, and role-based access control.
- Establishes a foundation for future MFA, passkeys, and advanced security features.

## ⚙️ Technical overview

- **Architecture:**
  - Feature-based FastAPI module.
  - Router → Service → Repository → PostgreSQL.
  - Security utilities handle password hashing, JWT operations, token generation, and verification.
  - Redis handles rate limiting and temporary security restrictions.
  - Auth uses the existing `User` model and does not duplicate user account information.

- **Data representation:**

  Four additional PostgreSQL models:

  **1. AuthSession**
  - Represents one authenticated user session/device.
  - `id` — internal primary key.
  - `public_id` — UUID exposed through the API.
  - `user_id` — FK to `users.id`.
  - `created_at` — session creation time.
  - `last_used_at` — last successful refresh/activity.
  - `expires_at` — absolute session expiration.
  - `revoked_at` — session revocation time.
  - `revocation_reason` — reason for termination.
  - `ip_address` — IP associated with the session.
  - `user_agent` — browser/device information.

  **2. RefreshToken**
  - Represents an individual refresh token in a session's rotation chain.
  - `id` — internal primary key.
  - `session_id` — FK to `auth_sessions.id`.
  - `token_hash` — unique hash of the original token.
  - `created_at` — issuance time.
  - `expires_at` — token expiration.
  - `revoked_at` — revocation time.
  - `replaced_by_id` — self-referencing FK to the replacement token.

  **3. EmailVerificationCode**
  - Stores temporary email verification challenges.
  - `id` — internal primary key.
  - `user_id` — FK to `users.id`.
  - `code_hash` — hash of the numeric verification code.
  - `created_at`, `expires_at`.
  - `attempts` — failed verification attempts.
  - `consumed_at` — successful use time.

  **4. PasswordResetToken**
  - Stores temporary password recovery tokens.
  - `id` — internal primary key.
  - `user_id` — FK to `users.id`.
  - `token_hash` — hash of the original random token.
  - `created_at`, `expires_at`.
  - `used_at` — successful use time.

  Existing `User` fields are reused:
  - `public_id` — external user identifier and JWT subject.
  - `email`, `hashed_password`.
  - `email_verified`.
  - `role`, `status`, `ban_reason`.
  - `last_login_at`.

- **Token management:**

  **Access Token**
  - JWT, short-lived.
  - Initial lifetime: 10 minutes.
  - Contains `sub`, `jti`, `iat`, `exp`, `iss`, `aud`, and token type.
  - `sub` contains `User.public_id`, not the internal database ID.
  - Access JWTs are not stored individually in PostgreSQL.
  - Signature, algorithm, issuer, audience, expiration, and token type must be validated.

  **Refresh Token**
  - Opaque random token generated using a cryptographically secure random generator.
  - Initial lifetime: 30 days, bounded by the session's absolute expiration.
  - Only its hash is stored in PostgreSQL.
  - Every successful refresh invalidates the previous token and creates a replacement.
  - A session contains one rotation chain.
  - Reuse of an already revoked token triggers revocation of the entire associated session.

  **Session lifetime**
  - Initial maximum session lifetime: 30 days.
  - Refresh does not extend the absolute expiration.
  - Expired or revoked sessions cannot issue new access tokens.

- **Authentication flow:**

  **Registration**
  1. Normalize email and validate registration data.
  2. Check case-insensitive email uniqueness.
  3. Hash the password using Argon2id.
  4. Create a user with `email_verified = false`.
  5. Generate and send a temporary numeric verification code.
  6. Do not grant normal authenticated access until email verification succeeds.

  **Email verification**
  1. Generate a cryptographically secure 6-digit code.
  2. Store only its hash.
  3. Code lifetime: 10 minutes.
  4. Maximum failed attempts: 5 per code.
  5. Resending invalidates previous active codes.
  6. Apply resend cooldown and rate limits.
  7. Successful verification sets `User.email_verified = true` and consumes the code.

  **Login**
  1. Normalize email.
  2. Retrieve the user and verify the password.
  3. Check account status and email verification.
  4. Create an `AuthSession`.
  5. Generate the first refresh token and store its hash.
  6. Issue an access JWT.
  7. Update `User.last_login_at`.

  **Refresh**
  1. Receive the refresh token through an HttpOnly cookie.
  2. Hash it and find the corresponding database record.
  3. Validate token expiration, revocation, session state, and user status.
  4. Atomically revoke the old token and create its replacement.
  5. Update session activity.
  6. Issue a new access JWT and refresh cookie.
  7. If an old revoked token is reused, revoke the entire session.

  **Logout**
  - Logout revokes the current session.
  - Logout-all revokes all active sessions belonging to the user.
  - Individual sessions can be revoked independently.
  - Logout should be idempotent: missing or already invalid refresh cookies must not prevent local session cleanup.

  **Password recovery**
  1. Accept an email address.
  2. Return the same public response regardless of account existence.
  3. Generate a cryptographically random single-use reset token.
  4. Store only its hash.
  5. Initial lifetime: 30 minutes.
  6. On successful reset, hash the new password and consume the token.
  7. Revoke all active user sessions after password change.

- **Authorization and account security:**
  - Check `User.status` when authenticating requests.
  - Banned and inactive accounts cannot log in or refresh sessions.
  - Account bans revoke all refresh sessions.
  - Role checks use the existing `UserRole`.
  - Email verification is required for normal authenticated access.
  - Access JWT lifetime limits the period in which an already-issued token remains valid.
  - Current user dependencies must check account status rather than trusting JWT claims alone.

- **Cookies and browser security:**
  - Access JWT is returned to the frontend and kept in memory.
  - Refresh token is stored in an HttpOnly cookie.
  - Cookie settings:
    - `HttpOnly = true` for refresh token.
    - `Secure = true` in production.
    - `SameSite = Lax` initially.
    - Path restricted to `/api/v1/auth`.
  - CSRF protection is required for cookie-based state-changing endpoints.
  - Validate Origin against the configured frontend origins.
  - Do not store refresh tokens in localStorage or sessionStorage.
  - Use HTTPS in production.
  - Configure CORS with explicit trusted origins.

- **Password security:**
  - Argon2id for password hashing.
  - Initial minimum password length: 15 characters.
  - Maximum accepted length: 128 characters.
  - No arbitrary mandatory uppercase, digit, or special-character combinations.
  - Do not truncate passwords.
  - Apply login rate limiting.
  - Future improvement: check passwords against known compromised password lists.

- **Rate limiting:**
  - Implement through Redis.
  - Login: initial limit of 5 attempts per minute, with additional account-based throttling.
  - Registration: rate-limit by IP.
  - Email verification: limit attempts per code and by IP/account.
  - Resend verification: cooldown and hourly limit.
  - Password recovery: limit by IP and normalized email.
  - Trust forwarded IP headers only from explicitly configured reverse proxies.

- **Processing flow:**
  - Router validates HTTP input, handles cookies, and delegates operations to services.
  - Services coordinate business logic and transactions.
  - Repositories handle PostgreSQL queries.
  - Security utilities handle cryptographic operations.
  - Redis handles temporary rate-limit counters.
  - Services explicitly manage transaction boundaries.
  - Refresh rotation and token replacement must be atomic.
  - Password changes, bans, and logout-all must revoke affected sessions.

- **Implementation stages:**
  1. Models and database migration.
  2. Pydantic schemas.
  3. Exceptions.
  4. Repositories.
  5. Security utilities.
  6. Registration and login services.
  7. Refresh and logout services.
  8. Email verification and password recovery services.
  9. Authentication dependencies and authorization.
  10. Router and cookies.
  11. Automated tests and security edge cases.

- **Testing requirements:**
  - Successful registration and login.
  - Duplicate email registration.
  - Invalid credentials.
  - Unverified, banned, and inactive accounts.
  - Expired access and refresh tokens.
  - Refresh rotation.
  - Reuse of revoked refresh tokens.
  - Concurrent refresh requests.
  - Logout current session and logout-all.
  - Independent session revocation.
  - Invalid and expired verification codes.
  - Password reset expiration and token reuse.
  - Password change revokes existing sessions.
  - CSRF and Origin validation.
  - Rate limiting and account enumeration protection.

- **Result:**

  A secure authentication system with independently managed sessions, short-lived access tokens, rotating refresh tokens, email verification, password recovery, and centralized account access control.

## 📝 Notes

- `User.id` is used for internal database relations; `User.public_id` is used in public API contracts and JWT identity.
- Access JWTs are not persisted in the database.
- Refresh tokens are associated with a specific `AuthSession`.
- A session represents one login/device and owns one refresh rotation chain.
- Hashes of opaque tokens are stored instead of the original secrets.
- Verification codes and password reset tokens must be single-use and time-limited.
- Email verification confirms mailbox access; it is not MFA.
- Password reset responses must not reveal whether an email exists.
- Bans are managed through the existing `User.status` and `ban_reason`.
- Age restrictions are postponed until a concrete business or legal requirement is defined.
- MFA/TOTP, passkeys, security audit events, and advanced device management are future extensions.
- Session IP and User-Agent are security metadata, not reliable proof of device identity.
- Token expiration and revocation timestamps must use timezone-aware UTC datetimes.
- Database constraints and indexes must support token lookup, active session queries, and expiration cleanup.
- Expired verification/reset records and old refresh-token history require periodic cleanup.

## 💡 Decisions

Importance:
🔴 High — architecture or behavior  
🟠 Medium — modification of partial functionality  
🟢 Low — correction without radical changes

### Decisions

- **[2026-12-22] 🔴 Separate authentication sessions from users**
  - Context: Users may authenticate from multiple devices.
  - Decision: Introduce `AuthSession` as an independent entity.
  - Alternatives: Store session information directly in `User`.
  - Consequences: Sessions can be listed and revoked independently.

- **[2026-12-22] 🔴 Refresh tokens are opaque and hash-stored**
  - Context: Database exposure must not reveal usable refresh credentials.
  - Decision: Generate random opaque tokens and persist only their hashes.
  - Alternatives: Store raw tokens or use long-lived JWT refresh tokens.
  - Consequences: Token validation requires a database lookup.

- **[2026-12-22] 🔴 Refresh token rotation and reuse detection**
  - Context: A stolen refresh token must not remain usable after rotation.
  - Decision: Replace the old token on every successful refresh and revoke the entire session when a revoked token is reused.
  - Consequences: Rotation must be atomic and protected against concurrent requests.

- **[2026-12-22] 🔴 Short-lived access JWT**
  - Context: Reduce the exposure window of compromised access tokens.
  - Decision: Initial access token lifetime is 10 minutes.
  - Consequences: Frontend must support refreshing access tokens.

- **[2026-12-22] 🔴 Absolute session expiration**
  - Context: Continuous refresh must not keep a compromised session alive indefinitely.
  - Decision: Initial maximum session lifetime is 30 days; refresh does not extend it.
  - Consequences: User must authenticate again after session expiration.

- **[2026-12-22] 🔴 Separate session and refresh token models**
  - Context: Device/session information and token rotation history have different responsibilities.
  - Decision: Use `AuthSession` and `RefreshToken` as separate models.
  - Consequences: One session can retain multiple historical refresh-token records.

- **[2026-12-22] 🔴 Email verification uses numeric codes**
  - Context: Numeric codes are easier to enter than long verification links.
  - Decision: Use 6-digit codes with a 10-minute lifetime, hash-only storage, and a maximum of 5 attempts.
  - Consequences: Resend cooldowns and rate limits are required.

- **[2026-12-22] 🔴 Password reset uses single-use random tokens**
  - Context: Password recovery requires a high-entropy credential.
  - Decision: Use a random token with a 30-minute lifetime and store only its hash.
  - Consequences: Successful password reset consumes the token and revokes existing sessions.

- **[2026-12-22] 🔴 Cookie-based refresh authentication**
  - Context: Avoid exposing long-lived refresh credentials to frontend JavaScript.
  - Decision: Store refresh tokens in HttpOnly cookies, with CSRF and Origin protection.
  - Consequences: Frontend must handle cookie credentials and CSRF protection.

- **[2026-12-22] 🔴 Account status is checked server-side**
  - Context: Bans and account restrictions must take effect independently of JWT expiration.
  - Decision: Authentication dependencies validate current account status.
  - Consequences: JWT claims alone are not sufficient to authorize a request.

- **[2026-12-22] 🟠 Argon2id and password policy**
  - Context: Password security should follow modern guidance without arbitrary composition rules.
  - Decision: Use Argon2id, a 15-character initial minimum, and a 128-character maximum.
  - Consequences: Password validation and hashing parameters must be consistently configured.

- **[2026-12-22] 🟠 Redis-based rate limiting**
  - Context: Authentication endpoints are exposed to brute-force and automated abuse.
  - Decision: Use Redis for rate limits and temporary counters.
  - Consequences: No separate login-attempt database model is needed initially.

- **[2026-12-22] 🟠 MFA, passkeys, and age restrictions postponed**
  - Context: Avoid unnecessary complexity and personal-data collection before requirements exist.
  - Decision: Keep these capabilities outside the first Auth implementation.
  - Consequences: The architecture should remain extensible for future additions.
  
- **[2026-12-29] 🟢 Auth repositories completed**
  - Context: Core authentication persistence implemented and tested.
  - Decision: Complete repository coverage, including rollback and concurrent refresh-token rotation.
  - Consequences: Proceed to Auth schemas and services.

- **[2026-12-29] 🟢 Refresh token rotation and storage**
  - Context: Protect refresh tokens against theft, replay, and concurrent rotation.
  - Decision: Store only SHA-256 token hashes. Rotate tokens atomically within a single transaction.
  - Consequences: Reuse detection must revoke the affected authentication session.

- **[2026-12-29] 🟢 Authentication session management**
  - Context: Support multiple devices and independent session control.
  - Decision: Manage authenticated devices through separate `AuthSession` records. Support single-session and all-session revocation.
  - Consequences: Validate user status during login and refresh operations.

- **[2026-12-29] 🟢 Cookie-based refresh tokens**
  - Context: Reduce exposure of long-lived authentication credentials.
  - Decision: Transmit refresh tokens through `HttpOnly` cookies with `Secure` in production and `SameSite=Lax`. Apply CSRF and Origin protection.
  - Consequences: Access tokens remain in frontend memory rather than persistent browser storage.

- **[2026-12-29] 🟢 Temporary verification codes**
  - Context: Avoid storing short-lived verification and recovery credentials in PostgreSQL.
  - Decision: Store temporary email verification and password recovery codes in Redis with expiration and attempt limits.
  - Consequences: Implement rate limiting and protection against brute-force attempts.

- **[2026-12-29] 🟢 Recovery email optional**
  - Context: Provide an additional account recovery method without making registration unnecessarily complicated.
  - Decision: Recovery email is optional during registration.
  - Consequences: Encourage users to add and verify a recovery email later.

- **[2026-12-22] 🟠 MFA, passkeys, and age restrictions postponed**
  - Context: Avoid unnecessary complexity and personal-data collection before requirements exist.
  - Decision: Keep these capabilities outside the first Auth implementation.
  - Consequences: The architecture should remain extensible for future additions.
  
- **[2027-01-02] 🟢 Refresh-token persistence and rotation hardened**
  - Context: Strengthen refresh-token lifecycle management and prevent inconsistent token states within an authentication session.
  - Decision:
    - Add `revoke_reason` to refresh tokens to record why a token was revoked.
    - Enforce a maximum of one active refresh token per session using a partial unique index.
    - Record `rotated` as the revocation reason when rotating a refresh token.
    - Persist revocation reasons when revoking individual tokens or all tokens belonging to a session.
    - Extend integration tests to cover these constraints and lifecycle scenarios.
  - Consequences: Refresh-token state is more consistent, revocation is auditable, and duplicate active tokens within a session are prevented at the database level.
# Auth

## 🎯 Short overview

The Auth module provides secure user authentication and session management for BudgetAI.

It handles registration, login, access token issuance, refresh token rotation, logout, email verification, password recovery, and access control.

The goal is to protect user accounts, prevent unauthorized access, and provide reliable session management across multiple devices.

## ⚙️ Technical overview

- **Architecture:**
  Feature-based FastAPI module. HTTP Router → Service → Repository → PostgreSQL. Security utilities handle password hashing, JWT operations, and secure token generation.

- **Data representation:**
  - `User` — existing model containing email, password hash, verification status, role, account status, and ban information.
  - `AuthSession` — user session, device information, expiration, activity, and revocation.
  - `RefreshToken` — hashed refresh token, expiration, revocation, and token rotation history.
  - `EmailVerificationCode` — hashed verification code, expiration, attempt limits, and usage status.
  - `PasswordResetToken` — hashed reset token, expiration, and single-use status.

- **Token management:**
  - Access Token — short-lived JWT used to authenticate API requests.
  - Refresh Token — cryptographically random opaque token stored in an HttpOnly cookie; only its hash is stored in PostgreSQL.
  - Refresh rotation — every successful refresh invalidates the previous token and issues a new one.
  - Reuse detection — reuse of an already revoked refresh token triggers revocation of the affected session.

- **Processing flow:**
  1. Registration creates a user with an unverified email and securely hashed password.
  2. Email verification confirms control over the mailbox using a temporary numeric code.
  3. Login validates credentials, account status, and verification policy, then creates a session and issues tokens.
  4. Access JWT authenticates requests; dependencies resolve the current user and check account status and permissions.
  5. Refresh rotates the token atomically and issues a new access token.
  6. Logout revokes the current session; logout-all revokes all user sessions.
  7. Password recovery uses a temporary, single-use token and invalidates existing sessions after password change.

- **Security:**
  - Argon2id for password hashing.
  - Cryptographically secure random token generation.
  - Hash-only storage for refresh, verification, and reset secrets.
  - Short access token lifetime and refresh rotation.
  - HttpOnly, Secure, SameSite cookies in production.
  - CSRF and Origin protection for cookie-based authentication endpoints.
  - Rate limiting and attempt restrictions through Redis.
  - Account status and role checks.
  - Atomic refresh rotation to prevent concurrent token reuse.
  - Generic responses for password recovery to prevent account enumeration.

- **Implementation stages:**
  1. Models and database migration.
  2. Pydantic schemas and exceptions.
  3. Repositories.
  4. Security utilities.
  5. Authentication and session services.
  6. Dependencies for current user and permissions.
  7. Router and API endpoints.
  8. Tests for normal flows, failures, expiration, revocation, and security edge cases.

- **Result:**

  A secure authentication system with independently managed user sessions, refresh token rotation, account verification, password recovery, and extensible access control.

## 📝 Notes

- `User.id` is used for internal database relations; `User.public_id` is used in public API and JWT identity.
- Access JWTs are not stored individually in PostgreSQL.
- Refresh tokens are associated with a specific user session.
- Email verification confirms mailbox access but does not provide MFA.
- User bans are managed through the existing `User.status` and `ban_reason`.
- Age restrictions are postponed until a concrete business or legal requirement is defined.
- MFA/TOTP, passkeys, security audit events, and advanced session management may be added later.

## 💡 Decisions

  Importance:
    🔴 High — architecture or behavior  
    🟠 Medium — partial functionality  
    🔵 Low — minor correction

**[2026-12-22] 🔴 Separate authentication sessions from users**

Authentication sessions are stored in `AuthSession`, allowing multiple devices per user and independent session revocation.

**[2026-12-22] 🔴 Refresh tokens are opaque and hash-stored**

Refresh tokens are random secrets, not JWTs. PostgreSQL stores only their hashes to reduce risk in case of database exposure.

**[2026-12-22] 🔴 Refresh token rotation and reuse detection**

Each refresh invalidates the previous token. Reuse of a revoked token triggers revocation of the affected session.

**[2026-12-22] 🔴 Access JWTs are short-lived**

Access tokens are validated cryptographically and are not individually persisted. Account status and permissions are checked server-side.

**[2026-12-22] 🟠 Email verification uses numeric codes**

Verification codes are time-limited, single-use, hash-stored, and protected by attempt and resend limits.

**[2026-12-22] 🟠 Security rate limiting uses Redis**

Login, registration, verification, and password recovery are protected by rate limits without introducing a separate database model for every attempt.

**[2026-12-22] 🟠 Age and MFA are postponed**

Additional age-related data and multi-factor authentication will be introduced only when requirements justify them.

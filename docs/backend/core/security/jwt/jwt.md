# JWT

## 🎯 Short overview

The JWT module is responsible for creating and validating JSON Web Tokens used for user authentication.

It provides a secure mechanism for issuing short-lived Access Tokens and extracting authenticated user information from them.

The module is part of the application security core and is independent of authentication business logic.

## ⚙️ Technical overview

- **Data representation:**

  - **Token format:** JWT (JSON Web Token).
  - **Algorithm:** HS256 (HMAC-SHA256).
  - **Signing key:** Secret key loaded from application settings (`JWT__SECRET_KEY`).
  - **Token type:** Access Token.
  - **Payload:**
    - `sub` — internal user ID.
    - `sid` — authentication session UUID.
    - `jti` — unique token identifier.
    - `type` — token type (`access`).
    - `iat` — token issuance timestamp.
    - `exp` — token expiration timestamp.
    - `iss` — token issuer.
    - `aud` — intended token audience.
  - **Expiration:** Configurable through `JWT__ACCESS_TOKEN_EXPIRE_MINUTES`.
  - **Library:** PyJWT.
  - **Storage:** Access Tokens are not stored in the database.

- **Processing flow:**

  1. **Token creation**
     - Receive the internal user ID and authentication session UUID.
     - Generate a unique `jti` using UUID4.
     - Set the issuance and expiration timestamps in UTC.
     - Build the JWT payload.
     - Sign the payload using the configured secret key and algorithm.
     - Return the encoded Access Token.

  2. **Token validation**
     - Receive the encoded JWT.
     - Verify its signature using the configured secret key.
     - Restrict accepted algorithms to the configured algorithm.
     - Validate expiration (`exp`), issuer (`iss`) and audience (`aud`).
     - Require all mandatory claims.
     - Validate the token type (`access`).
     - Validate the payload structure and data types.
     - Return the validated payload or `None` if validation fails.

  3. **User identification**
     - Extract the internal user ID (`sub`) from a successfully validated payload.
     - Return `None` if the token is invalid.

  4. **Authentication integration**
     - Authentication dependencies use the validated payload to identify the user.
     - The session identifier (`sid`) can be used to verify the associated authentication session.
     - User status and session revocation are checked by the authentication layer, not by the JWT utility itself.

- **Result:**

  The module provides a centralized mechanism for issuing and validating signed Access Tokens. It ensures token integrity, expiration, issuer and audience validation, and provides the information required by the authentication layer to identify the user and session.

## 📝 Notes

- JWT is signed, not encrypted. Its payload must not contain passwords, secrets, or sensitive personal information.
- The signing key must be generated using a cryptographically secure random generator and contain at least 32 random bytes for HS256.
- The secret key must never be committed to the repository.
- Argon2 automatically generates and manages password salts. JWT signing does not require an additional salt.
- Access Tokens are short-lived. Immediate session revocation requires an additional session validation mechanism.
- Refresh Tokens are not JWTs. They are cryptographically random opaque tokens, stored in the database as SHA-256 hashes.
- The frontend should keep the Access Token in memory rather than `localStorage` or `sessionStorage`.
- JWT validation failures must not expose internal cryptographic or parsing errors to clients.
- The module must not contain authentication business logic, database queries, or HTTP response handling.

## 💡 Decisions

- [2026-12-29] 🔴 JWT as the Access Token format

  JWT is used for short-lived Access Tokens to provide signed, verifiable authentication claims.

- [2026-12-29] 🔴 HS256 signing algorithm

  HS256 is selected as the initial signing algorithm. A single server-side secret key is used for signing and verification.

- [2026-12-29] 🔴 Separate Access and Refresh Token mechanisms

  Access Tokens use JWT. Refresh Tokens use cryptographically secure random values and are managed through authentication sessions and database records.

- [2026-12-29] 🔴 Short-lived Access Tokens

  Access Token lifetime is configurable through application settings. The initial configured lifetime is 30 minutes.

- [2026-12-29] 🔴 Session-bound Access Tokens

  Every Access Token contains a session identifier (`sid`) and a unique token identifier (`jti`) to support session-aware authentication and future security extensions.

- [2026-12-29] 🟠 Centralized JWT implementation

  JWT creation and validation are implemented in `app/core/security/jwt.py` to avoid duplicated token-handling logic across application features.
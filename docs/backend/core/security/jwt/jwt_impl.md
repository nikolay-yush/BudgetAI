# JWT Implementation

## 🎯 Purpose

This document describes the current JWT implementation in BudgetAI, including its public functions, configuration, validation rules, and testing coverage.

It serves as a reference for developers working with authentication and security modules.

## ⚙️ Implementation

### 1. Module structure

```text
app/
└── core/
    └── security/
        ├── __init__.py
        └── jwt.py
```

### 2. Configuration

JWT settings are defined in the application configuration.

| Setting | Description | Current value |
|---|---|---|
| `JWT__SECRET_KEY` | Secret key used for signing and verification | Environment variable |
| `JWT__ALGORITHM` | JWT signing algorithm | `HS256` |
| `JWT__ACCESS_TOKEN_EXPIRE_MINUTES` | Access Token lifetime | `30` |
| `JWT__REFRESH_TOKEN_EXPIRE_DAYS` | Refresh Token lifetime | `30` |
| `JWT__ISSUER` | Token issuer | Configurable |
| `JWT__AUDIENCE` | Intended token audience | Configurable |

The secret key must be generated using a cryptographically secure random generator.

Example:

```bash
openssl rand -hex 32
```

Never store production secrets in the repository.

### 3. Public functions

#### `create_access_token(user_id, session_id)`

Creates a signed Access Token.

**Arguments:**
- `user_id` — internal user ID.
- `session_id` — authentication session UUID.

**Returns:**
- Encoded JWT string.

#### `decode_access_token(token)`

Validates and decodes an Access Token.

**Validation includes:**
- Signature verification.
- Allowed signing algorithm.
- Expiration.
- Issuer and audience.
- Required claims.
- Token type.
- Payload structure.

**Returns:**
- `AccessTokenPayload` if validation succeeds.
- `None` if validation fails.

#### `get_user_id_from_access_token(token)`

Extracts the internal user ID from a valid Access Token.

**Returns:**
- User ID if the token is valid.
- `None` otherwise.

### 4. Security rules

- Only the configured JWT algorithm is accepted.
- Invalid, expired, malformed, or incorrectly signed tokens are rejected.
- Tokens with an incorrect `type` claim are rejected.
- Mandatory claims must be present.
- The signing secret must remain private.
- JWT payloads must not contain sensitive information.
- Token validation errors must not expose internal implementation details.

### 5. Integration boundaries

The JWT module is responsible only for token creation and cryptographic validation.

The authentication feature is responsible for:

- Loading the authenticated user.
- Checking user status and ban restrictions.
- Checking whether the associated session is active.
- Handling session revocation.
- Managing Refresh Token rotation.

### 6. Testing

Test module:

```text
tests/
└── core/
    └── security/
        └── test_jwt.py
```

The tests cover:

- Access Token creation.
- Successful token decoding.
- Invalid signature rejection.
- Expired token rejection.
- Incorrect token type rejection.
- Malformed token rejection.
- Invalid payload rejection.

**Last recorded test result:** 13 passed, 1 warning.

The warning concerned an intentionally short secret key used in a test case. It should be kept at a minimum of 32 bytes even in test fixtures.

## 📝 Notes

- Access Tokens are not persisted in PostgreSQL.
- Refresh Tokens are handled separately by the authentication feature.
- The JWT module must remain independent of FastAPI, database sessions, and Redis.
- Changes to claims or validation rules must be reflected in the tests and module documentation.

## 💡 Decisions

- [2026-12-29] 🔴 JWT implementation centralized in `core/security/jwt.py`.

  Token creation and validation are implemented in one place to ensure consistent security rules.

- [2026-12-29] 🔴 Authentication logic separated from JWT utilities.

  User and session validation belong to the authentication feature, not the JWT module.

- [2026-12-29] 🟠 Public functions return predictable results.

  Invalid tokens return `None` instead of exposing low-level JWT or parsing exceptions.
## Data Model (Sessions & Refresh Tokens)

Access JWT is stateless and **not stored in the database** (short-lived; revocation is handled via session lifecycle/TTL trade-offs documented separately). Server-side state tracks login sessions and refresh token rotation.

### `AuthSession`
Represents a logical user session (e.g., a browser or device login).

| Field | Type / Constraint | Notes |
| :--- | :--- | :--- |
| `id` | PK | Internal identifier |
| `public_id` | UUID, unique | External session ID for API responses / session management |
| `user_id` | FK -> `users.id` | Session owner |
| `created_at` | timestamp | Login time |
| `last_used_at` | timestamp | Last refresh/activity timestamp |
| `expires_at` | timestamp | Hard session lifetime cap |
| `revoked_at` | timestamp, nullable | Set when session is explicitly revoked or invalidated |
| `ip_address` | string / inet, nullable | Client IP at login (consider masking/retention in prod) |
| `user_agent` | string, nullable | Device/client metadata |

### `RefreshToken`
Represents a single issued refresh token bound to an `AuthSession`.

| Field | Type / Constraint | Notes |
| :--- | :--- | :--- |
| `id` | PK | Internal identifier |
| `session_id` | FK -> `AuthSession.id` | Parent session |
| `token_hash` | string, unique | Cryptographic hash of the opaque refresh token (never store raw token) |
| `created_at` | timestamp | Issuance time |
| `expires_at` | timestamp | Refresh token expiration |
| `revoked_at` | timestamp, nullable | Set on rotation or explicit revocation |
| `replaced_by_id` | FK -> `RefreshToken.id`, nullable | Points to the successor token after rotation (audit & reuse detection) |
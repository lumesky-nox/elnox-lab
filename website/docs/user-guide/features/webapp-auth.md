---
title: "Webapp Authentication"
description: "Configure remote sign-in for the Elnox gateway Webapp and remote Desktop connections."
---

# Webapp Authentication

When the Elnox gateway serves the [Webapp](../desktop.md#use-the-desktop-workspace-from-a-browser) on loopback (`127.0.0.1`, `::1`, or `localhost`) with no `webapp.public_url`, `elnox webapp` opens it with a private one-use link — no sign-in gate is needed.

The moment you make the Webapp reachable beyond loopback — by setting `webapp.host` to `0.0.0.0`, `::`, or a LAN/Tailscale IP, or by setting `webapp.public_url` for a reverse proxy or tunnel — the gateway engages its **sign-in gate**. Every browser request and WebSocket connection must authenticate against a configured sign-in provider, or the gateway refuses to start the Webapp listener.

Four bundled sign-in providers ship out of the box:

- **[Username and password](#username-password)** — quickest option for a trusted LAN or VPN (no external identity provider). **Not suitable for direct public-internet exposure.**
- **[Self-hosted OIDC](#self-hosted-oidc)** — bring your own OpenID Connect identity provider (Keycloak, Authentik, Zitadel, Authelia, Auth0, Okta, Google, etc.). Suitable for public-internet exposure when fronted by a conformant OIDC server.
- **[Deployment session token](#deployment-session-token)** — for secret-managed, token-only deployments (Nix/agenix, headless remote Desktop connections) using `ELNOX_DASHBOARD_SESSION_TOKEN`.

## Quickstarts

### Trusted LAN / VPN with Username and Password

```bash
elnox webapp password --username admin
elnox webapp --host 0.0.0.0
```

Use username/password only on a trusted LAN or behind a VPN such as Tailscale — never expose a password-only Webapp directly to the public internet.

### Self-Hosted OIDC (Keycloak, Authentik, Okta, etc.)

1. Register a **public PKCE (S256)** OIDC client in your identity provider with redirect URI `https://elnox.example.com/auth/callback` (or `http://localhost:9120/auth/callback` for local testing).
2. Configure the issuer, client ID, and Webapp public URL in `~/.elnox/config.yaml`:

```yaml
webapp:
  enabled: true
  host: 0.0.0.0
  port: 9120
  public_url: "https://elnox.example.com"

dashboard:
  oauth:
    provider: self-hosted
    self_hosted:
      issuer: "https://auth.example.com/application/o/elnox/"
      client_id: "elnox-webapp"
```

3. Restart the gateway and open the Webapp:

```bash
elnox webapp --host 0.0.0.0
```

See the full [Keycloak worked example](#worked-example-keycloak) below.

## One owner per Elnox {#one-owner-per-elnox}

Elnox is a personal agent with one owner. Sign-in only decides whether a browser or remote app may open the Webapp; it never creates a second identity. **Everyone who signs in acts as you**: they see and resume the same chats, share the same memory, drive the same agent with the same tools, and get the same terminal on this machine. There are no per-user chat lists, memories, or permissions inside one profile, and none are planned.

To give several people Elnox, give each person their own:

- **[Agent](../profiles.md)**, for people who trust each other on one host: `elnox profile create <name>` gives that person their own config, chats, memory, and skills. Agents multiplexed on the default gateway share its Webapp and sign-in, and anyone signed in can switch between them. To give an agent its own Webapp port and sign-in, mark it `gateway.standalone: true` so it runs its own gateway and configure its own `webapp:` and sign-in settings. Even then, an agent is separate, not a sandbox: agents under one OS user can read each other's files through the terminal and file tools.
- **Instance**, when people must not reach each other's data: a separate OS user, container, VM, or machine running its own Elnox with its own sign-in. This is the boundary [SECURITY.md](https://github.com/NousResearch/hermes-agent/blob/main/SECURITY.md) §2.2 names for keeping people's data apart.

Which sign-in providers can admit more than one account:

| Provider | Accounts it admits |
|----------|--------------------|
| Username/password (`basic`) | One: the configured username |
| Deployment session token (`session-token`) | One provisioned token |
| Self-hosted OIDC (`self-hosted`) | **Every account your IdP lets into the app**; Elnox cannot tell how many |
| Third-party provider plugin | Unknown, unless the plugin sets `single_account = True` |

When the sign-in gate engages with a provider that can admit more than one account, the gateway logs a warning once at startup, `elnox doctor` shows it under **Dashboard Sign-in**, and Desktop's **Web Access** pane shows it while the Webapp is served. The warning stays even when your IdP app is limited to one account, because Elnox cannot see that setting. Restrict the app to yourself in the IdP, or give each person their own profile or instance.

## When the sign-in gate engages

| Configuration | Sign-in gate | How you open it |
|---------------|--------------|-----------------|
| `webapp.host: 127.0.0.1` / `::1` / `localhost` and no `webapp.public_url` | **OFF** | `elnox webapp` opens a private one-use link |
| `webapp.host: 0.0.0.0`, `::`, or a LAN/Tailscale IP | **ON** | Open the Webapp URL and sign in with a configured provider |
| `webapp.public_url` set to a non-loopback origin (even with `webapp.host: 127.0.0.1`) | **ON** | Open `webapp.public_url` through your proxy/tunnel and sign in |

There is **no `--insecure` or unauthenticated public-bind mode**. Any non-loopback bind or non-loopback `webapp.public_url` always requires at least one configured sign-in provider. If you want auth-free access from another machine, keep `webapp.host: 127.0.0.1` with no `webapp.public_url` and connect over an SSH tunnel.

### Fail-closed semantics

If the sign-in gate would engage but **no** `DashboardAuthProvider` is configured, Elnox **fails closed** — it never serves an unauthenticated remote Webapp:

- When the gateway's Webapp listener is refused, the gateway still runs and serves local native clients (CLI, TUI, local Desktop) on loopback, while keeping the Webapp off. Run `elnox webapp --status` to see the exact reason and fix it, then restart the gateway (`elnox gateway restart`).
- The gateway reads sign-in provider settings from **its own** environment, `~/.elnox/.env`, and `~/.elnox/config.yaml`. Credentials given only to a separate process do not reach the gateway.
- When a sign-in refusal stops a gated listener from starting at all, Elnox prints the exact reason on stderr and exits with:
  - **`78` (`EX_CONFIG`)** when configuration decided the refusal (missing provider settings). Generated systemd units (`RestartPreventExitStatus=78`) and launchd services stop restarting until you fix the config and run `elnox gateway start`.
  - **`1`** when a restart may register a provider (a non-bundled plugin that could register a provider failed to load, or plugin loading had not finished). Generated units retry automatically.

## Username and password {#username-password}

For a self-hosted homelab or VPN setup without an external identity provider, the bundled `plugins/dashboard_auth/basic` plugin registers a `DashboardAuthProvider` named `basic` that authenticates with a **username and password**.

Sessions are HMAC-signed tokens minted by the server itself (no database, no external IdP). Password hashing uses stdlib `scrypt`. The signing key is bound to the configured username and password, so changing either immediately ends every existing session. Logging out revokes that session (and its renewals) via `dashboard_auth/basic-revoked-sessions.json` in the Elnox home.

:::warning Use on trusted networks only — not the public internet
Username/password protects a single shared credential with no external identity provider, MFA, or per-user accounts. Use it only on a **trusted LAN** or behind a **VPN** (such as Tailscale). For any internet-facing Webapp, use [Nous Research](#nous-research) or [Self-hosted OIDC](#self-hosted-oidc) instead.
:::

### Setting the password (`elnox webapp password`)

```bash
# Interactive prompt (asks twice, never echoes the password)
elnox webapp password --username admin

# Non-interactive (scripts, containers, secret mounts)
elnox webapp password --username admin --password-stdin < /run/secrets/webapp_password
```

`elnox webapp password` writes `username`, an scrypt `password_hash` (never plaintext), and a signing `secret` (if missing) under `dashboard.basic_auth` in `config.yaml`, and re-enables the bundled `basic` plugin if `plugins.disabled` lists it. Restart the gateway afterward (`elnox gateway restart`) — the gateway reads credentials at startup, and starting with a new password invalidates all earlier sign-ins.

- `--username USERNAME` — username to sign in with (default: existing configured username, else `admin`). Spaces are refused.
- `--password-stdin` — read the password from the first line of stdin (must be a pipe or file, not a terminal; UTF-8, max 1024 bytes, non-empty).
- Add `-p <profile>` to configure a standalone agent's own gateway; agents multiplexed on the default gateway use the default home's sign-in (`elnox -p default webapp password`).

See [CLI Reference → `elnox webapp password`](../../reference/cli-commands.md#elnox-webapp-password) for exit codes and `.env` override behavior.

### Configuration and environment overrides

Like other providers, `basic` reads `config.yaml` (canonical) with non-empty environment variables taking precedence. It activates only when `username` plus either `password_hash` (preferred) or `password` are set.

```yaml
dashboard:
  basic_auth:
    username: admin
    # Preferred — no plaintext at rest. Prefer `elnox webapp password`, or compute with:
    #   python -c "from plugins.dashboard_auth.basic import hash_password; print(hash_password('PW'))"
    password_hash: "scrypt$16384$8$1$...$..."
    # Or plaintext (hashed in-memory at load; less safe at rest):
    # password: "s3cret"
    secret: "<32+ random bytes, base64 or hex>"  # token-signing key
    session_ttl_seconds: 43200                    # optional; access-token lifetime (default 12h)
```

| Env var | Overrides | Notes |
|---------|-----------|-------|
| `ELNOX_DASHBOARD_BASIC_AUTH_USERNAME` | `dashboard.basic_auth.username` | Required to activate |
| `ELNOX_DASHBOARD_BASIC_AUTH_PASSWORD_HASH` | `dashboard.basic_auth.password_hash` | Preferred (no plaintext at rest) |
| `ELNOX_DASHBOARD_BASIC_AUTH_PASSWORD` | `dashboard.basic_auth.password` | Plaintext; **wins over a config `password_hash`** for env rotation |
| `ELNOX_DASHBOARD_BASIC_AUTH_SECRET` | `dashboard.basic_auth.secret` | Token-signing key (32+ random bytes) |
| `ELNOX_DASHBOARD_BASIC_AUTH_TTL_SECONDS` | `dashboard.basic_auth.session_ttl_seconds` | Access-token lifetime in seconds |

:::caution Set an explicit `secret` for stable sessions
When `secret` is empty, a random per-process key is generated, so **every session is logged out on restart**. `elnox webapp password` generates and saves a persistent `secret` automatically; if configuring via env vars in Docker or systemd, set `ELNOX_DASHBOARD_BASIC_AUTH_SECRET` to a real random value (e.g. `openssl rand -base64 32`) — never a literal unexpanded shell string.
:::

The `/auth/password-login` endpoint is rate-limited per client IP (default 10 attempts/minute → HTTP `429`) and returns a single generic `401 Invalid credentials` for both unknown users and wrong passwords, preventing username enumeration.

### Writing your own password provider

Any plugin can register a custom password provider (for LDAP bind, a credentials database, etc.): set `supports_password = True` on a `DashboardAuthProvider` subclass and implement `complete_password_login(*, username, password) -> Session` (raising `InvalidCredentialsError` on rejection or `ProviderError` when the backing store is unreachable). The OAuth `start_login` / `complete_login` methods can raise `NotImplementedError`. The framework handles the login form, cookies, refresh, and audit logging.

## Deployment session token {#deployment-session-token}

The bundled `plugins/dashboard_auth/session_token` plugin makes `ELNOX_DASHBOARD_SESSION_TOKEN` a first-class gated-mode credential for secret-managed, token-only deployments (such as Nix/agenix provisioning `ELNOX_DASHBOARD_SESSION_TOKEN=file:<path>` and Elnox Desktop remote connections configured with **Session token** auth).

When `ELNOX_DASHBOARD_SESSION_TOKEN` is provisioned, the provider registers automatically and constant-time-compares presented credentials on both REST (`X-Elnox-Session-Token` or `Authorization: Bearer`, with Bearer winning if both are sent; only this provider accepts `X-Elnox-Session-Token`) and WebSockets (`/api/ws?token=`). There is **no browser login flow**: `/login` displays a note explaining the token channel instead of sign-in buttons, and the provider is excluded from auto-SSO redirects.

:::warning Treat the token like a password
The provisioned token grants full access to whoever holds it. Provision it from a secret manager (never a Nix store path) and rotate by redeploying the secret. There is no per-user identity behind it — for browser access or internet-facing hosts, prefer [Nous Research](#nous-research) or [Self-hosted OIDC](#self-hosted-oidc).
:::

To disable the session-token provider while keeping the env var internal-only (for example when authenticating the gate with OAuth or basic auth instead):

```yaml
dashboard:
  session_token_auth:
    enabled: false
```

Verify a token-gated Webapp:

```bash
curl -s http://<host>:9120/api/status | jq '.auth_required, .auth_providers'
# true
# ["session-token"]

curl -s -o /dev/null -w '%{http_code}\n' \
  -H "Authorization: Bearer $TOKEN" http://<host>:9120/api/auth/me
# 200
```

## Self-hosted OIDC {#self-hosted-oidc}

The bundled `plugins/dashboard_auth/self_hosted` plugin authenticates the Webapp against any conformant OpenID Connect identity provider — no per-IdP code and no Nous Portal involved:

> **Authentik · Keycloak · Zitadel · Authelia · Auth0 · Okta · Google · …**

The provider auto-loads and registers itself only once configured.

### Configuration

Configure an **issuer** and a **client_id**. The plugin discovers `authorization_endpoint`, `token_endpoint`, and `jwks_uri` from `{issuer}/.well-known/openid-configuration`. Both **public PKCE clients** (no secret) and **confidential clients** (with `client_secret` layered on top of PKCE) are supported.

**`config.yaml`** (canonical):

```yaml
dashboard:
  oauth:
    provider: self-hosted
    self_hosted:
      issuer: "https://auth.example.com/application/o/elnox/"   # required
      client_id: "elnox-webapp"                                 # required
      scopes: "openid profile email"                             # optional (default)
      # client_secret: ""                                        # optional; prefer ELNOX_DASHBOARD_OIDC_CLIENT_SECRET in .env
      id_token_leeway: 60                                        # optional; seconds of clock-skew tolerance
```

**Environment overrides** (non-empty env wins over `config.yaml`):

| Env var | Overrides | Notes |
|---------|-----------|-------|
| `ELNOX_DASHBOARD_OIDC_ISSUER` | `dashboard.oauth.self_hosted.issuer` | OIDC issuer URL (required) |
| `ELNOX_DASHBOARD_OIDC_CLIENT_ID` | `dashboard.oauth.self_hosted.client_id` | OIDC client ID (required) |
| `ELNOX_DASHBOARD_OIDC_CLIENT_SECRET` | `dashboard.oauth.self_hosted.client_secret` | Optional secret for confidential clients (always layered on top of PKCE; keep in `.env` or secret store rather than `config.yaml`) |
| `ELNOX_DASHBOARD_OIDC_SCOPES` | `dashboard.oauth.self_hosted.scopes` | Default: `openid profile email` |

In your IdP, register an Authorization Code + PKCE (`S256`) client and add `<webapp.public_url>/auth/callback` (or `http://<host>:<port>/auth/callback`) as an allowed redirect URI. Leave `client_secret` blank for a public client; when set, Elnox authenticates at the token endpoint using `client_secret_post` if the IdP advertises it exclusively, otherwise HTTP Basic (RFC 6749 §2.3.1), while still sending PKCE.

### Claims verification

Every account your IdP admits acts as the machine owner ([one owner per Elnox](#one-owner-per-elnox)). Restrict the application to your own account in the IdP (for example Okta app assignment, Microsoft Entra "Assignment required", or a single-user Google Workspace assignment). Elnox warns at startup and in `elnox doctor` whenever `self-hosted` is configured because it cannot inspect your IdP's assignment rules.

The plugin verifies the OIDC **ID token** (`RS256` / `ES256`) against the discovered `jwks_uri`, pinning `iss` and `aud` to your configured `issuer` and `client_id`. Time claims (`exp`/`nbf`/`iat`) allow `id_token_leeway` seconds of clock skew (default `60`; `0` for strict verification; invalid values fail closed to `0`). Claims map onto the session as:

| Session field | OIDC claim(s) |
|---------------|---------------|
| `user_id` | `sub` (required) |
| `email` | `email` |
| `display_name` | `name` → `preferred_username` → `nickname` → `email` |
| `org_id` | `org_id` / `organization`, else joined `groups` |

The access token is treated as opaque. Endpoint URLs must be HTTPS (loopback `http://` is permitted for local development IdPs), and the discovery document's `issuer` must match your configured issuer (a trailing-slash difference is tolerated). Refresh tokens, when issued by the IdP, drive silent re-auth via `refresh_token`, and logout calls RFC 7009 `revocation_endpoint` when advertised.

### Worked example: Keycloak

[Keycloak](https://www.keycloak.org/) runs as a single dev container with standard OIDC discovery, making it quick to test end-to-end with `elnox webapp` on port `9120`.

**1. Start Keycloak with a pre-configured realm.** Save `realm-elnox.json`:

```json
{
  "realm": "elnox",
  "enabled": true,
  "clients": [
    {
      "clientId": "elnox-webapp",
      "name": "Elnox Agent Webapp",
      "enabled": true,
      "publicClient": true,
      "standardFlowEnabled": true,
      "protocol": "openid-connect",
      "redirectUris": ["http://localhost:9120/auth/callback"],
      "webOrigins": ["http://localhost:9120"],
      "attributes": { "pkce.code.challenge.method": "S256" }
    }
  ],
  "users": [
    {
      "username": "testuser",
      "enabled": true,
      "emailVerified": true,
      "email": "testuser@example.com",
      "firstName": "Test",
      "lastName": "User",
      "credentials": [
        { "type": "password", "value": "testpassword", "temporary": false }
      ]
    }
  ]
}
```

Start Keycloak 26+ importing that realm:

```bash
docker run --rm -p 8080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  -v "$PWD/realm-elnox.json:/opt/keycloak/data/import/realm-elnox.json:ro" \
  quay.io/keycloak/keycloak:26.0 \
  start-dev --import-realm
```

Discovery is now live at `http://localhost:8080/realms/elnox/.well-known/openid-configuration`.

**2. Configure the Webapp and start the gateway.** Loopback `http://` issuers are allowed for local testing (HTTPS is required for non-loopback issuers):

```bash
elnox config set webapp.public_url http://localhost:9120
elnox config set dashboard.oauth.provider self-hosted
elnox config set dashboard.oauth.self_hosted.issuer http://localhost:8080/realms/elnox
elnox config set dashboard.oauth.self_hosted.client_id elnox-webapp
elnox webapp --host 0.0.0.0 --port 9120 --no-open
```

`webapp.public_url` tells the Webapp its callback URL is `http://localhost:9120/auth/callback` — matching the Keycloak client above — and `--host 0.0.0.0` restarts the gateway with the sign-in gate engaged.

**3. Sign in.** Open `http://localhost:9120/`, click **Sign in with Self-Hosted OIDC**, authenticate at Keycloak as `testuser` / `testpassword`, and return to the authenticated Webapp. `GET /api/auth/me` returns the verified session (`provider: self-hosted`, `email: testuser@example.com`).

> If you expose the Webapp on a different origin (e.g. `https://elnox.example.com`), update `webapp.public_url` and add `https://elnox.example.com/auth/callback` to **Valid redirect URIs** in Keycloak.

## Public URL and trusted proxies {#public-url-and-trusted-proxies}

:::important Use `webapp.public_url` — not `ELNOX_DASHBOARD_PUBLIC_URL`
The gateway Webapp reads **`webapp.public_url`** in `config.yaml`. It **never** reads `dashboard.public_url` or `ELNOX_DASHBOARD_PUBLIC_URL` — those legacy settings apply only to the standalone dashboard.
:::

When `webapp.public_url` is set:

- **Callback URL:** OAuth redirects use `<webapp.public_url>/auth/callback` verbatim (ignoring `X-Forwarded-Prefix`, so path prefixes baked into `webapp.public_url` are never doubled).
- **Host / Origin guard:** The exact hostname (and port, if non-default) in `webapp.public_url` is added to the HTTP `Host` and WebSocket `Origin` allowlist. Wildcards and suffix matches are never accepted, preserving DNS-rebinding protection.
- **Auth gate always engages for non-loopback public hosts:** Even when `webapp.host` stays on `127.0.0.1` (for a reverse proxy on the same machine), a non-loopback `webapp.public_url` turns on the sign-in gate and refuses to start without a configured auth provider.
- **Canonical host redirect:** If a user begins `/auth/login` or `/auth/native/authorize` on an alias hostname, Elnox redirects to the same sign-in path on the `webapp.public_url` host so cookies land on the callback host.
- **Validation:** `webapp.public_url` must be a valid `http://` or `https://` URL with no embedded credentials, query string, or fragment; invalid values keep the Webapp listener off.

### `dashboard.trusted_proxies`

The Webapp listener reads `dashboard.trusted_proxies` in `config.yaml`:

```yaml
webapp:
  enabled: true
  host: 0.0.0.0
  port: 9120
  public_url: "https://elnox.example.com"

dashboard:
  trusted_proxies:
    - "172.20.0.5"        # exact proxy IP
    # Or a bounded CIDR for a dedicated proxy-only network:
    # - "172.20.0.0/24"
```

- **Loopback proxies are trusted automatically.** If nginx, Caddy, or Tailscale Serve runs on the same machine and proxies to `http://127.0.0.1:9120`, you do not need to list `127.0.0.1` in `trusted_proxies`.
- **Proxies in another container or host** must be listed explicitly by exact IP or a bounded CIDR for a dedicated proxy network. Elnox rejects `*`, `0.0.0.0/0`, and `::/0`.
- Only trusted peers may supply `X-Forwarded-Proto` (which controls the `Secure` flag on session and PKCE cookies) and `X-Forwarded-For` (used for password-login rate limits, native sign-in caps, and auth audit log IPs). Without a trusted-proxy entry, clients behind that proxy share the proxy's rate-limit bucket and audit entries log the proxy IP.

### Example: Tailscale Serve

Tailscale Serve terminates tailnet-only HTTPS on `https://<machine>.<tailnet>.ts.net` while forwarding to loopback `127.0.0.1:9120`:

Set `webapp.public_url` to the HTTPS address and configure a sign-in provider before starting the Webapp.

```bash
elnox webapp --host 127.0.0.1 --port 9120 --no-open
tailscale serve --bg http://127.0.0.1:9120
```

Because `webapp.public_url` is a non-loopback HTTPS origin, the sign-in gate engages automatically while `webapp.host` stays private on `127.0.0.1`.

## Cookies set

| Name | Lifetime | Notes |
|------|----------|-------|
| `elnox_session_at` | Token TTL (12h default for basic) | `HttpOnly`, `SameSite=Lax`, `Secure` when HTTPS |
| `elnox_session_pkce` | 10 min | `HttpOnly`; holds PKCE verifier and provider hint during login round trip. `SameSite=None; Secure` over HTTPS (required to survive cross-site IdP redirects in Chromium); `SameSite=Lax` on loopback HTTP |
| `elnox_session_rt` | Refresh token TTL | `HttpOnly`, `SameSite=Lax`, `Secure` when HTTPS; omitted when the provider does not issue a refresh token |

All cookies use `Path=/`. The `Secure` flag is enabled whenever the Webapp is reached over HTTPS (including `X-Forwarded-Proto: https` from a loopback or `trusted_proxies` TLS terminator).

## Logout

- **Single browser:** sign out from the Webapp UI (`POST /auth/logout`), which clears the session cookies and redirects to `/login` (and calls the provider's revocation hook when supported).
- **Every browser at once:** run `elnox webapp --sign-out` on the host. It closes active Webapp sockets (including Agent Screen viewers), revokes one-use loopback links, and forces every browser logged in through the sign-in gate to sign in again. Native Elnox apps (Desktop / mobile) that signed in on their own stay signed in.

## Audit log

Every login start, success, failure, session-verify failure, and `peer_control` action is written as a JSON line to `$ELNOX_HOME/logs/dashboard-auth.log`. Sensitive fields (`access_token`, `refresh_token`, `code`, `code_verifier`, `state`, `Authorization` header) are redacted before writing.

## Custom providers {#custom-providers}

To plug in a custom OAuth, OIDC, or password identity provider, write a Elnox plugin that registers a `DashboardAuthProvider`:

```python
# ~/.elnox/plugins/dashboard-auth-myidp/__init__.py
from elnox_cli.dashboard_auth import DashboardAuthProvider, Session, LoginStart

class MyIdPProvider(DashboardAuthProvider):
    name = "myidp"
    display_name = "My Identity Provider"

    def start_login(self, *, redirect_uri): ...
    def complete_login(self, *, code, state, code_verifier, redirect_uri): ...
    def verify_session(self, *, access_token): ...
    def refresh_session(self, *, refresh_token): ...
    def revoke_session(self, *, refresh_token): ...

def register(ctx):
    ctx.register_dashboard_auth_provider(MyIdPProvider())
```

Multiple providers can be registered side by side; `/login` lists all of them so the user can choose.

Important provider hooks and flags:

- **Logout & refresh replay:** Override `revoke_access_session(access_token=...)` when access tokens can outlive refresh tokens (logout passes the access-token cookie too). Set `refresh_reuse_detection = False` when a used refresh token stays valid, so the gate's 30-second refresh replay cache never serves a rotation revoked by logout.
- **Native-app bearer isolation:** Behind the Webapp sign-in gate, a standalone bearer token (`Authorization: Bearer` or WebSocket `?token=`) is accepted only when no browser login on that listener could hold it, preventing cookie tokens from bypassing `elnox webapp --sign-out`. Three classes qualify: tokens minted by that listener's `/auth/native/*` flow, the deployment session token (`ELNOX_DASHBOARD_SESSION_TOKEN` while `session-token` is enabled), and tokens issued directly by an IdP to a native app. For the last case, override `issued_to_native_app(token=...) -> bool` (only that same provider's `verify_session` may then accept the token; `/auth/native/refresh` refuses it; exceptions fail closed to `False`). The bundled Nous provider returns `True` for Portal machine passes (`hdk_` Desktop, `hmb_` mobile, or `act` claim derived from a Elnox install login) matching its portal URL and `client_id`, and `False` for browser (`acg_`) tokens.
- **Single-account declaration:** Set `single_account = True` only when the provider itself can never admit more than one account. Left unset, Elnox surfaces the multi-account owner warning at startup, in `elnox doctor`, and in Desktop's **Web Access** pane ([one owner per Elnox](#one-owner-per-elnox)).

## Non-interactive (bearer-token) auth

Alongside interactive login, `DashboardAuthProvider` supports **non-interactive, service-to-service** endpoints via `supports_token = True` and `verify_token(token=...)`. On a valid `Authorization: Bearer <token>`, a `TokenPrincipal` is attached at `request.state.token_principal` for the endpoints that provider marks token-authable — no cookie, redirect, or refresh.

The bundled **drain** provider (`plugins/dashboard_auth/drain`) uses this mechanism: `ELNOX_DASHBOARD_DRAIN_SECRET` enables constant-time bearer auth for `/api/gateway/drain`. It fails closed if the secret is shorter than the entropy minimum (< 256 bits) and is a no-op when unset. Tuning knobs (`scope`, `min_secret_chars`) live under `dashboard.drain_auth` in `config.yaml`.

## Peer passes (`/api/peer`)

A provider can accept **peer passes** (`supports_peer_pass = True` + `verify_peer_pass(token=...)`): short-lived tokens minted for one agent that let another Elnox agent call this agent's API server through the gateway listener without holding `API_SERVER_KEY`:

- `/api/peer/<path>` forwards to the gateway API server on loopback and attaches the API server key; `/api/peer/p/<profile>/<path>` targets a specific agent (matching the API server's `/p/<profile>/` naming, where `elnox` is the default agent unless an agent has that name).
- Permissions are scoped per route:
  - `agents:message` covers what `elnox peer` uses in the agent's Bot Chat only (health, capabilities, finding/creating/reading Bot Chat, plain/streaming turns, and runs). Turns execute with the agent's tools (terminal included), so a messaging pass lets its holder ask the agent to perform tasks, while overriding model, system prompt, or history requires `agents:control`.
  - `agents:control` includes messaging in any session plus run approvals, clarify/steer/resolve-unknown, session listing/fork/messages/model/rename/delete, scheduled jobs (which keep running after the pass expires), models/skills/toolsets, and chat completions/responses. Only `agents:control` may set or receive `X-Elnox-Session-Key`.
- Every chat turn and run is attributed to the verified pass holder regardless of the request body.
- Non-allowlisted paths (including `/api/cron/fire`, platform event intake, RoomLink grants, and `/health/detailed`) are never forwarded.
- A sleeping or restarting gateway returns `503` with `Retry-After`; a request dropped after receipt returns `502 peer_gateway_dropped` with no retry hint.
- Peer passes are verified independently of `verify_token` and interactive sessions: a peer pass never authorizes other token routes or opens a Webapp session.
- `GET /api/status` advertises `peer_access` (`1` when a registered provider accepts peer passes, else `0`). Issuers should mint passes only for agents reporting `peer_access >= 1`.
- Control actions log `peer_control` events to `logs/dashboard-auth.log` and record `peer_principal` on created jobs.


## Verifying the gate

Check the running gateway and Webapp listener status:

```bash
elnox webapp --status
```

Probe the public `/api/status` endpoint from any reachable machine to confirm the gate is active and lists the expected provider(s):

```bash
curl -s http://<host>:9120/api/status | jq '.auth_required, .auth_providers'
# true
# ["basic"]     # or ["self-hosted"], ["session-token"]
```

- `auth_required: true` and your provider in `auth_providers` → the gate is active and ready.
- `auth_required: false` → the Webapp is bound to loopback with no `webapp.public_url`.
- `elnox webapp --status` reports the Webapp is off → read the printed reason (missing auth provider, invalid `webapp.public_url`, or port conflict), fix it, and run `elnox gateway restart`.

After signing in through the browser (or with a token), `GET /api/auth/me` returns the verified session identity and provider name.

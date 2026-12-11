# Threat checklist

## Secrets and configuration
- [ ] `.env` is ignored by Git; no real secret is committed.
- [ ] `.env.example` contains placeholders only.
- [ ] Production secrets are injected by a managed secret store/platform.
- [ ] Secrets are not logged, returned by endpoints, or exposed in errors.
- [ ] Credentials have rotation and revocation procedures.

## Authentication and authorization
- [ ] All non-public routes require authentication.
- [ ] Authentication failures reveal no credential details.
- [ ] Production uses per-client identities, not a shared key.
- [ ] Permissions are limited to each identity's actual responsibilities.
- [ ] Administrative and operational actions have explicit authorization.

## Input and data
- [ ] Input types, lengths, allowed values, and pagination are bounded.
- [ ] ORM queries use bound parameters.
- [ ] Errors do not expose stack traces or database internals.
- [ ] Data collection and retention are minimized and documented.

## Runtime and infrastructure
- [ ] TLS is enforced.
- [ ] Process runs as a non-root account.
- [ ] Database user has only required privileges.
- [ ] Database network access is restricted.
- [ ] Rate and request-size limits are configured.
- [ ] Dependencies are locked and vulnerability-scanned.
- [ ] Backups, restore tests, monitoring, and security logs exist.
- [ ] Production docs/debug endpoints are disabled or access-controlled.

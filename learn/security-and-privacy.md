---
title: "Security and privacy"
description: "How Sunbird RC protects registry data and signing keys, what it leaves to you, and the limits to know about in the current releases."
---

# Security and privacy

How Sunbird RC protects registry data and signing keys, and what stays your responsibility. This page describes
**Registry {{version:registry}}** and **Credentials {{version:credentials}}**.

## At a glance

| Area | Registry | Credentials |
| --- | --- | --- |
| Authentication | OpenID Connect tokens from [Keycloak](/help/terminology#keycloak) (or another provider) | None in the docs' setups (Credential Issuance has none; the setups turn it off on Identity and Credential Schema): keep the services on a private network |
| Authorization | Roles and record ownership, set per schema | None: whoever can reach a service can call it |
| Data protection | Private and internal fields; optional encryption of private fields | Credentials are signed; private keys stay in [Vault](/help/terminology#vault) |
| [Consent](/help/terminology#consent) | Field-level consent carried in the token | The [holder](/help/terminology#holder) chooses what to disclose from their [wallet](/help/terminology#wallet) ([OpenID4VP](/help/terminology#openid4vp)) |
| Audit | Audit records, on by default (`audit_enabled`), for entity types with an `<Entity>_Audit` schema | Not provided |
| [Revocation](/help/terminology#revocation) | The Registry keeps a list of revoked credentials | Recorded in the database; see [Revocation](#revocation) for its limits |

## Registry

**Authentication.** The Registry accepts OpenID Connect bearer tokens and checks them against the [issuer](/help/terminology#issuer) it is
configured with (`OAUTH2_RESOURCES_0_URI`). Keycloak is the supported provider and ships in the Docker Compose and
Helm setups; it can broker sign-in from other identity providers. See
[Identity providers and SSO](/registry/identity/identity-providers).

**Authorization.** Each schema says who may create and manage records (`roles`) and who may invite (`inviteRoles`),
by Keycloak realm role, or `anonymous` for open access. A record's owners, listed in its `osOwner`, can read and
change their own record. These checks apply only with `authentication_enabled=true`, which the Docker Compose and Helm
setups turn on; with it off, anyone who can reach the Registry can read and change any record. See
[Schema configuration](/registry/schemas/schema-configuration#osconfig-extensions).

**Field visibility.** A schema marks fields as private (`privateFields`: visible to the owner, and to third parties
with consent) or internal (`internalFields`: never returned). Search leaves out private and internal fields. Events the
Registry emits (for example to the Metrics service) drop them by default, or mask or hash them (`privateFieldConfig`).

**Encryption of private fields.** Off by default. With `encryption_enabled=true`, the Registry sends private fields to the encryption service (AES-GCM or
RSA-OAEP) before storing them, and decrypts them on read. The encryption service is not in the Docker Compose or Helm
setups: run it from the full `sunbird-rc-core` Compose file. Everything else is stored as written; use your database's
and disk's own encryption at rest.

**Consent.** An owner's consent is carried in their token (the `consent` claim), and the consent endpoint returns
only the fields consented to. Consent is revoked by hand; there is no time-limited or count-limited consent. See
[Consent API](/registry/architecture/technical-specification#consent-api).

**Audit.** With `audit_enabled`, the Registry writes an audit record for each change, to the database (for each
entity type that has an `<Entity>_Audit` schema) or to files. With signing on, `audit_vc_enabled` signs the audit
records too. See [Configuration files](/registry/configure/configuration-files).

## Credentials

**No authentication of their own.** As set up on this site (Docker Compose and Helm), the Identity, [Credential Schema](/help/terminology#credential-schema)
and Credential Issuance services accept every request: the Credential Issuance service has no authentication at all,
and the others run with it turned off. Anyone who can reach them can issue, revoke and sign. Keep them on a private
network that only your own systems reach: in production their ports listen only on `BIND_ADDRESS`, and only the OID4VC
service's wallet-facing routes are public. See [Credentials with Docker Compose](/credentials/install/docker-compose#production).
The same goes for the Registry's Claims service.

**Keys in Vault.** Each issuer's private key is created by the Identity service and stored in HashiCorp Vault (KV
version 2); it is never returned by an API. [Verifiers](/help/terminology#verifier) check signatures with the public key in the issuer's [DID](/help/terminology#did)
document. Credentials are signed with Ed25519, RSA or ES256 (P-256). The docs' setups reach Vault over plain HTTP
(the Identity service uses whatever `VAULT_BASE_URL` says, so HTTPS works too): keep Vault on the same private network. In production, give the Identity service a token that can only use
the key store, not the root token, and plan for unsealing: after a restart Vault stays sealed until it is unsealed,
by hand or with auto-unseal (see [Kubernetes (Helm)](/use/kubernetes#vault-credentials)).

**Holder binding.** Through OpenID4VP, a holder proves control of a credential with their own wallet key, and
discloses only what the verifier's query asks for, with their consent. See
[Wallet integration](/credentials/wallets/wallet-integration).

## Revocation

* **Credentials:** revoking a credential marks it revoked in the Credential Issuance service's database. In
  {{version:credentials}} only verifying it by id (`GET /credentials/{id}/verify`) reports that. The [status list](/help/terminology#status-list)
  {{status:credentials-status-list}} doesn't work, so a verifier that checks a credential it was handed, including
  through OpenID4VP, does not see the revocation. See [Revocation](/credentials/architecture/technical-specification#revocation).
* **Registry:** revoking, updating or deleting a record revokes its credential. The Registry's Verify API shows the
  revocation only when you verify by the credential's id (`false`); verifying the whole credential still returns `true`. See [Entity APIs](/registry/api-reference/registry#revoke-a-credential).

## What you are responsible for

Sunbird RC is software you run, not a hosted service. As the adopter, you are responsible for:

* **Hosting and the network:** the servers, keeping internal services private, and HTTPS on everything public, with
  certificates you renew. The production sections of the setup pages show how.
* **Data protection compliance:** deciding what personal data you hold, on what legal basis, for how long, and
  meeting the data protection law that applies to you.
* **Key custody:** Vault, its unseal or recovery keys (kept apart from its data), and its backups. Losing Vault loses
  the issuers' private keys. See [Backup and restore](/registry/configure/backup-and-restore).
* **Secrets and accounts:** changing every default password and secret, and controlling who can use the Keycloak
  administration console.
* **Operations:** backups, upgrades, monitoring and incident response. See [Troubleshooting](/use/troubleshooting).

One Sunbird RC instance serves one organisation's administrators: there is no multi-tenancy in the current releases
(see the [Authority Service](/learn/core-capabilities#authority-service), in development).

Report security vulnerabilities privately, through **Security → Report a vulnerability** on the
[sunbird-rc-core repository](https://github.com/Sunbird-RC/sunbird-rc-core/security), never in a public issue.

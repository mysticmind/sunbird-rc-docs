---
title: "Use existing data stores"
description: "Build a registry on data you already hold: invite from it, load trusted records, or pre-fill sign-up."
---

# Use existing data stores

If accurate data already exists in another database, build on it instead of starting from scratch. The Registry has no
import feature: these are patterns to build with its APIs.

| Pattern | How | Note |
| --- | --- | --- |
| **Invite from your data** | For each existing record, call the [invite API](/registry/api-reference/registry#invite-an-entity). The Registry creates the record and its owner's sign-in account | Invited records aren't signed (see [Signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2)) |
| **Load trusted records** | Create each record with an administrator token (`POST /api/v1/{entityName}`); for large volumes, turn on asynchronous creation through Kafka (`async_enabled`) | Records are signed when the schema has a credential template |
| **Pre-fill sign-up** | In your own portal, look up the user's existing data by a key such as email, phone or a national id, pre-fill the form, and let them check it before registering | |

In every pattern, fields that aren't self-declared still need checking: through [attestation policies](/registry/schemas/schema-configuration#attestation-policies), or your existing checks (an OTP for a phone or email, for example).

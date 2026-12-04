---
title: "Create your own schemas"
---

# Create your own schemas

Each registry stores data as entities, and an entity is defined by its schema.

## The example entities

The examples in these guides use two entity types, `Teacher` and `Student`:

| Entity      | Fields                                              | Required                                 |
| ----------- | --------------------------------------------------- | ---------------------------------------- |
| **Teacher** | `name`, `phoneNumber`, `email`, `subject`, `school` | `name`, `phoneNumber`, `email`, `school` |
| **Student** | `name`, `phoneNumber`, `email`, `school`            | all four                                 |

`subject` on a Teacher is one of Math, Hindi, English, History, Geography, Physics, Chemistry, Biology.

::: info
Setting `school` on a Student makes a claim (that the student attends that school) which can be attested by a teacher from the same school.
:::

## Write a schema

Save this as `Student.json` (the file name is up to you; the entity's name comes from `title`):

```json [Student.json]
{
  "$schema": "http://json-schema.org/draft-07/schema",
  "type": "object",
  "title": "Student",
  "required": ["Student"],
  "definitions": {
    "Student": {
      "$id": "#/properties/Student",
      "type": "object",
      "properties": {
        "name": { "type": "string" },
        "phoneNumber": { "type": "string" },
        "email": { "type": "string" },
        "school": { "type": "string" },
        "passwordToken": { "type": "string" }
      },
      "required": ["name", "phoneNumber", "email", "school"]
    }
  },
  "properties": { "Student": { "$ref": "#/definitions/Student" } },
  "_osConfig": {
    "uniqueIndexFields": ["phoneNumber"],
    "privateFields": ["$.phoneNumber"],
    "internalFields": ["$.school"],
    "systemFields": ["osCreatedAt", "osUpdatedAt", "osCreatedBy", "osUpdatedBy"],
    "roles": ["admin"],
    "inviteRoles": ["admin"],
    "ownershipAttributes": [
      { "email": "/email", "mobile": "/phoneNumber", "userId": "/phoneNumber", "password": "/passwordToken" }
    ],
    "attestationPolicies": [
      {
        "name": "studentInstituteAttest",
        "additionalInput": { "enrollmentNumber": { "type": "string" } },
        "attestationProperties": { "name": "$.name", "educationDetails": "$.school" },
        "type": "MANUAL",
        "attestorPlugin": "did:internal:ClaimPluginActor?entity=Teacher",
        "conditions": "(ATTESTOR#$.school#.contains(REQUESTER#$.educationDetails#))"
      }
    ],
    "certificateTemplates": {
      "svg": "https://<your-host>/templates/StudentCertificate.svg"
    }
  }
}
```

In `conditions`, `ATTESTOR#...#` paths point into the attestor's record, but `REQUESTER#...#` paths point into the attested data, named as in `attestationProperties` (here `educationDetails`, which holds the student's `school`), not into the student's record.

The top-level `title` must match the entity's name under `definitions`: the Registry rejects a schema without it. To have records signed, add a `credentialTemplate` (see [Signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2)).

## Adding a new entity

Place the schema JSON in the schemas folder:

| Setup | Schema folder |
| --- | --- |
| [Docker Compose setup](/registry/install/docker-compose) | `schemas/`, next to `docker-compose.yml` |
| [Kubernetes (Helm)](/use/kubernetes) | `files/schemas/` in the chart, or your own ConfigMap (`schemas.existingConfigMap`) |
| Running from source | `java/registry/src/main/resources/public/_schemas` (create it; rebuild after changes, since the files are copied at build time) |

The Registry reads schema files when it starts, so restart it. With Docker Compose:

```bash
docker compose restart registry && docker compose up -d --wait registry
```

On Kubernetes, upgrade the release: the chart puts the schemas in a ConfigMap and restarts the Registry when they change. See [Schemas](/use/kubernetes#schemas) for the commands.

**Next:** [Schema configuration](/registry/schemas/schema-configuration) for privacy, ownership and attestation, then [Using the APIs](/registry/api-reference/registry/using-the-apis). Other reading paths: [Where to start](/learn/where-to-start).

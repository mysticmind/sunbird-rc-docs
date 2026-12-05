---
title: "Create your own schemas"
---

# Create your own schemas

Each registry stores data as entities, each defined by a schema: a JSON Schema (draft-07) document plus Sunbird RC's `_osConfig` settings. These examples, a `Teacher` and a `Student` the teacher attests, are the ones the other Registry guides use.

## Write the schemas

One file per entity type; the file name is up to you, and the entity's name comes from `title`, which must match the
entity's name under `definitions` (the Registry rejects a schema without it). Save these two in your schemas folder
(see [below](#adding-a-new-entity)); [Using the APIs](/registry/api-reference/registry/using-the-apis) runs against them.

::: code-group
```json [Teacher.json]
{
  "$schema": "http://json-schema.org/draft-07/schema",
  "type": "object",
  "title": "Teacher",
  "required": ["Teacher"],
  "definitions": {
    "Teacher": {
      "$id": "#/properties/Teacher",
      "type": "object",
      "properties": {
        "name": { "type": "string" },
        "phoneNumber": { "type": "string" },
        "email": { "type": "string" },
        "subject": {
          "type": "string",
          "enum": ["Math", "Hindi", "English", "History", "Geography", "Physics", "Chemistry", "Biology"]
        },
        "school": { "type": "string" }
      },
      "required": ["name", "phoneNumber", "email", "school"]
    }
  },
  "properties": { "Teacher": { "$ref": "#/definitions/Teacher" } },
  "_osConfig": {
    "uniqueIndexFields": ["phoneNumber"],
    "privateFields": ["$.phoneNumber", "$.email"],
    "roles": ["admin"],
    "inviteRoles": ["anonymous"],
    "ownershipAttributes": [{ "email": "/email", "mobile": "/phoneNumber", "userId": "/phoneNumber" }]
  }
}
```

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
    "roles": ["admin"],
    "inviteRoles": ["anonymous"],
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
    ]
  }
}
```
:::

What the settings do (all in [Schema configuration](/registry/schemas/schema-configuration)):

* **`inviteRoles: ["anonymous"]`:** anyone can invite (no token); `roles: ["admin"]` keeps other writes to administrators and each record's owner. Keep `anonymous` out of the Teacher's `roles`: the Registry finds a signed-in attestor's own record by searching as its owner, which finds nothing when `roles` is `anonymous`, so the teacher would see no claims.
* **`ownershipAttributes`:** each invite creates a Keycloak account for the owner, who signs in with the phone number as user name. The Student's `password` takes a password from the record (see [Custom passwords](/registry/schemas/create-schemas-with-custom-password)); without one, the default password applies.
* **`privateFields`** and **`internalFields`** are left out of search; the owner still reads them. In v2.1.0 the two behave the same way (see [Schema configuration](/registry/schemas/schema-configuration)).
* **`attestationPolicies`:** a teacher attests a student's name and school. In `conditions`, `ATTESTOR#...#` paths point into the attestor's record, and `REQUESTER#...#` paths into the attested data, named as in `attestationProperties` (here `educationDetails`, the student's `school`).

To have records signed, add a `credentialTemplate` (see [Signed credentials](/registry/install/docker-compose#signed-credentials-signature-v2)).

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

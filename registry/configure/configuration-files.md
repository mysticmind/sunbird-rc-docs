---
title: "Configuration files"
---

# Configuration files

The config files behind audit, notifications and view templates. For registry-core environment variables, see the [Environment Variable Reference](/registry/configure/environment-variables).

::::::: tabs
== Audit

Sunbird RC logs schema-level `ADD`/`READ`/`UPDATE`/`DELETE`/`SEARCH` operations. Two logging modes:

| Mode       | Where logs go                                                     | Requires                                                                                                                                                                                                             |
| ---------- | ----------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `FILE`     | Files, with a 30 MB rolling policy                                | Nothing                                                                                                                                                                                                                    |
| `DATABASE` | The configured primary database, and Elasticsearch too if it is the search provider | An `<Entity>_Audit` schema for each audited entity: copy [`raw_audit_schema.json`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/{{version:registry}}/java/registry/src/main/resources/raw_audit_schema.json), replace `<ENTITY_SCHEMA>` with the entity name (see [`Teacher_Audit.json.sample`](https://github.com/Sunbird-RC/sunbird-rc-core/blob/{{version:registry}}/java/registry/src/main/resources/Teacher_Audit.json.sample)), and put it with your schemas. Without it, nothing is written |

Turn it on with `audit_enabled`; see `audit_frame_store`, `audit_suffix`, `audit_suffixSeparator` in the [Environment Variable Reference](/registry/configure/environment-variables).

== Notifications

Sunbird RC can notify an entity's owner on invite, create, update and delete. Configure notification templates per schema, per operation: `create`, `update`, `invite`, `delete`; each a list, so multiple templates per operation are supported. (A `revoke` template is accepted but not sent in v2.1.0.) Notifications go to the owner's email and mobile from `ownershipAttributes`, when `notification_enabled=true`.

Both email (`subject` + `body`) and SMS (`body` only) are supported. Delivery is either:

| Mode                 | How it works                                                                                                               |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Asynchronous (Kafka) | The registry publishes a message to the configured topic; the notification service consumes it and sends the notification. |
| Synchronous (API)    | The registry calls the notification service directly.                                                                      |

The Notification Service itself expects SMS/SMTP gateway config (email goes through Gmail's SMTP server only); see its env vars in the [Environment Variable Reference](/registry/configure/environment-variables#notification-service).

== View Templates

View templates reshape a record in a response: rename or hide fields, compute new ones with JEXL expressions, or call your own provider functions. For a `Person`:

```json [person\_view\_template.json]
{
  "id": "personDefaultView1",
  "subject": "Person",
  "fields": [
    { "name": "firstName", "title": "NAME" },
    { "name": "lastName", "display": true },
    { "name": "nationalIdentifier", "title": "OS number", "display": false },
    { "title": "Name in passport", "function": "#/functionDefinitions/concat($lastName, $firstName)" },
    { "title": "Name as in DL", "function": "#/functionDefinitions/userDefinedConcat($firstName, $lastName)" }
  ],
  "functionDefinitions": [
    { "name": "concat", "result": "arg1 + \", \" + arg2" },
    { "name": "userDefinedConcat", "provider": "dev.sunbirdrc.provider.SampleViewFunctionProvider" }
  ]
}
```

Applied to this record:

```json
{ "Person": { "nationalIdentifier": "nid823", "firstName": "Ram", "lastName": "Moorthy", "gender": "MALE", "dob": "1990-12-10" } }
```

...produces:

```json
{ "Person": { "NAME": "Ram", "lastName": "Moorthy", "Name in passport": "Moorthy, Ram", "Name as in DL": "Ram : Moorthy" } }
```

Fields default to `"display": true`; set `"display": false` to hide a field while still keeping it available for internal referencing (e.g. `nationalIdentifier` above).

Put view template files in a `views/` folder on the registry's classpath (`/home/sunbirdrc/config/views/` in the image; the docs' Docker Compose setup doesn't mount one, so add a volume for it).

**Applying a template**, by its file name: to a read, in a `viewTemplateId` header. With `REGISTRY` set to the Registry's address (`http://localhost:8081` with the [Docker Compose setup](/registry/install/docker-compose)), `TOKEN` to an access token (see [Generate a token](/registry/api-reference/registry/using-the-apis#generate-a-token)) and `PERSON_ID` to a record's `osid`:

```bash
curl -sS "$REGISTRY/api/v1/Person/$PERSON_ID" -H 'viewTemplateId: person_view_template.json' -H "Authorization: Bearer $TOKEN"
```

To a search, in the request body: `"viewTemplateId": "person_view_template.json"`, or the template itself as `"viewTemplate"`:

```json
{ "filters": {}, "viewTemplateId": "person_view_template.json" }
```
:::::::


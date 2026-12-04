---
title: "FAQs"
---

# FAQs

## General Section

### Who is responsible for developing and maintaining Sunbird RC?

Sunbird RC is available under the MIT open-source license. All components included in Sunbird RC are developed as open-source and are freely accessible to anyone across the globe. The copyright is held by the International Institute of Information Technology, Bangalore (IIITB), on behalf of COSS, and the current maintainer is listed in the [sunbird-rc-core README](https://github.com/Sunbird-RC/sunbird-rc-core#maintainer).

### Can an entity self-host it? What support is available to facilitate the process?

Yes. Entities can host Sunbird RC themselves and keep full control of their data. Consulting and system integrator organizations can be engaged to help with installation, configuration, operation, monitoring and management. See [Get started](/use/getting-started) and the [Developer Guide](/use/developer-guide).

### How can countries/organizations benefit from this?

Sunbird RC offers entities the freedom to utilize, manage, and distribute the platform as they wish, without any restrictions on modifications or distribution. This flexibility allows entities to tailor the software to their specific needs and deploy it at scale to benefit their citizens/users.

### Can we use only Verifiable Credentials component of Sunbird RC?

Yes. The Credentials services (identity, credential schema, credential issuance and the optional OID4VC service) run without the Registry. See [Issue credentials from your own system](/credentials/guides/issue-from-your-system).

### What makes Sunbird RC verifiable credentials secure and tamper-proof?

Each credential carries a digital signature made with the issuer's private key (Ed25519, RSA, or ES256 on P-256), which is held in HashiCorp Vault and never leaves the Identity service. Any change to the credential breaks the signature, and verifiers check it with the issuer's public key from its DID document. The QR code on a rendered credential links to its verify endpoint by default, or with `QR_TYPE=W3C_VC` contains the whole signed credential, encoded with MOSIP PixelPass. See [Standards and Interoperability](/learn/standards-and-interoperability).

### Can the credentials issued by Sunbird RC be in multiple languages?

Yes. A credential is rendered (as HTML or PDF) from a template attached to its schema, and the template can be in any language. Organizations and countries can provide templates in the languages their citizens use.

### Are the credentials issued by Sunbird RC usable offline?

Partly. A credential can be held and presented offline. Verifying it needs the issuer's public key (from its DID document), and checking revocation needs the issuer's deployment (in v2.1.0.1, verifying by id; the status list doesn't work). A verifier that has cached the issuer's DID document can check the signature offline, but cannot confirm revocation without the network.

### Does Sunbird RC support bulk issuance of credentials via file upload?

The Registry can onboard entities in bulk from a CSV file. A separate bulk issuance service (`sunbird-rc-bulk-issuance`) sits between a bulk upload and Sunbird RC; it is not part of the Docker Compose setup.

### How long does it take to get a test instance of RC running?

If you already have the necessary schemas prepared, configuring RC should be a relatively quick process, possibly taking only a few hours. The docker compose file is readily accessible for this purpose.

The process of defining the schemas is similar to designing a database or entity-relationship model. It involves starting with identifying the entities and their relationships, determining the actions or flows that need to be supported, and ultimately specifying the fields for each entity.

### Do the private fields get stored as encrypted format?

Yes, if you turn encryption on. Encryption is off by default, and the encryption service is not in the [Docker Compose setup](/registry/install/docker-compose#not-included): run `encryption-service` (from the full `sunbird-rc-core` Compose file) and set `ENCRYPTION_ENABLED=true` for the registry to encrypt private fields through it.

### Is there a sandbox environment available for testing the Sunbird RC registry engine and API handshakes?

Yes, Sunbird RC provides sandboxes and demos for testing and getting familiar with the platform's capabilities.

One of them is the [education walkthrough](/learn/use-case-walkthroughs#education), which shows how Sunbird RC can be used in an education context. For complete examples you can run locally, see the [reference implementations](https://github.com/Sunbird-RC/sunbird-rc-reference-implementations).

### How do we deploy Sunbird RC?

With Docker Compose, for development and production alike: see [Docker Compose Setup](/registry/install/docker-compose) for the Registry (with the Credentials services as an option) and [Credentials Docker Compose Setup](/credentials/install/services-setup) for the Credentials services on their own. Each has a production section. For production across several nodes, or at national scale, use [Kubernetes (Helm)](/registry/install/helm).

### How are the security and privacy concerns handled when working with verifiable identity?

Credentials are signed with the issuer's private key, which is held in HashiCorp Vault and never returned; only the public key is shared, and verifiers use it to check the signature. Holders prove control of a credential with their own wallet key when presenting it through OpenID4VP. Registry data is protected by field-level privacy, consent and, optionally, encryption of private fields.

### How can I follow updates?

Sunbird RC provides multiple channels through which you can follow updates and stay informed about the latest developments. These channels include:

* **GitHub**: Sunbird RC's [GitHub repository](https://github.com/orgs/Sunbird-RC/repositories) is the primary source for technical and project management updates. You can follow the repository to receive notifications about new releases, bug fixes, and other technical updates.
* **Social accounts**: Sunbird maintains active social media accounts on [Twitter](https://twitter.com/Sunbird_EkStep) and [LinkedIn](https://www.linkedin.com/company/sunbirdbuildingblocks/). By following these accounts, you can receive regular updates and news about the platform, as well as insights from the Sunbird team.
* **GitHub Discussions and Discord**: Sunbird RC has active discussion forums on [GitHub](https://github.com/orgs/Sunbird-RC/discussions) and [Discord](https://discord.gg/Q5mvw2mGC8), where community members can engage with one another and discuss topics related to the platform. These forums are a great way to stay connected with the Sunbird RC community and get involved in ongoing discussions.

### How can I contribute/participate?

Sunbird RC welcomes contributions from the community. There are several ways in which you can contribute, including:

**Reporting bugs/requesting features**: If you encounter any issues while using Sunbird RC or have suggestions for new features, you can [report ](https://github.com/Sunbird-RC/sunbird-rc-core/issues/new/choose)them on the project's GitHub repository. This helps the Sunbird RC team identify and address issues more quickly.

**Contributing to the core registry:** If you have experience with software development, you can contribute to the core registry by submitting bug fixes, code improvements, or new features. You can do this by submitting a pull request on the Sunbird RC GitHub repository.

**Improving documentation:** Another way to contribute to Sunbird RC is by improving the documentation. This can include updating existing documentation, adding new sections, or improving the clarity and accuracy of the documentation.

### How do I get started? Which services should I start, and which repository should I use?

1. Start with [Where to start](/learn/where-to-start), which gives a reading path for your role.
2. Read the [Registry architecture](/registry/architecture/high-level-architecture) and [Credentials architecture](/credentials/architecture/high-level-architecture).
3. Write down your requirements and the features you will use.
4. Run a setup from [Get started](/use/getting-started):
   * Credentials only: [Issue credentials from your own system](/credentials/guides/issue-from-your-system), which runs the Credentials services on their own with Docker Compose.
   * Registry and credentials: [Docker Compose Setup](/registry/install/docker-compose), which starts both.
5. [Create your own schemas](/registry/schemas/creating-your-own-schemas) and [configure them](/registry/schemas/schema-configuration).
6. For complete examples on the current release, see the [reference implementations](https://github.com/Sunbird-RC/sunbird-rc-reference-implementations).
7. If you are still stuck, use the site search, or ask on Discord or GitHub Discussions.

### What is the difference between a credential schema and a registry schema?

**Credential schema**: a JSON Schema (draft 2019-09) wrapped in the W3C Credentials Community Group VC JSON Schema 2.0 envelope. It is created and managed with the Credential Schema service, and the Credential Issuance service uses it to validate the credential subject when issuing a verifiable credential.

**Registry schema**: a JSON Schema (draft-07), used by the registry service. It is responsible for:

1. Creating the APIs for an entity managed in the registry.
2. The registry's schema configuration, under the `_osConfig` key. See [Schema configuration](/registry/schemas/schema-configuration).

### What are the differences between registry release v1 and release v2?

The main change is how the Registry signs credentials: from v2 it can use the legacy signer (Signature V1) or the Credentials services (Signature V2), chosen with `signature_provider`. v2 also paginates the list-entity and search APIs, with a different response structure. See [What changed from v1 to v2](/use/for-existing-adopters#what-changed-from-v1-to-v2) for the full comparison, and the release notes for details.

## Registry Section

### Can an existing database, which gets routinely updated tho’ Business processes of department, be used as a source to create and dynamically update a sunbird powered registry?

Yes, we can treat the Sunbird-registry as a master registry (a layer above the source databases), which is updateable (hence, “live” at all times) by any approved changes in the source databases. However, what constitutes an “update” and how should a “change in the source database” result in an “update” in the master-registry is determined by the business processes & rules established by the program. Technically, this is feasible.

### Can excel sheet or other dBs be used as an one time source for creating a registry?

Yes, this can be done through scripts that allow bulk import of the source data into the registry.

### Can we configure rules-based validation on data which comes into the registry either through API or data being input through a form?

Yes, since Sunbird RC supports defining a registry schema using a JSON Schema format, the properties can be defined with validations like mentioned here: [https://json-schema.org/draft/2019-09/json-schema-validation.html#:\\~:text=JSON%20Schema%20validation%20asserts%20constraints,descriptive%20metadata%20and%20usage%20hints](https://json-schema.org/draft/2019-09/json-schema-validation.html#:\\~:text=JSON%20Schema%20validation%20asserts%20constraints,descriptive%20metadata%20and%20usage%20hints).

### Is there a facility to easily create a form for inputting data into registry followed by approval process?

The current releases provide the APIs, including attestation (“approval”) workflows, and you build forms against them. The Sunbird RC UI ([`sunbird-rc-ui`](https://github.com/Sunbird-RC/sunbird-rc-ui)), a separate, older reference UI that is not part of the current releases, generates dynamic forms from the schema and supports approval workflows.

### Can schema be re-defined (i.e., adding some extra data fields or removing certain fields)? If Yes, how versioning is managed and what happens to existing requests with old schema.

No, it doesn't support versioning now. This needs to be handled manually outside Sunbird RC 2.

### Can validations be defined at field level, at the database level and also at the user interface level?

Yes, field and user interface level validations can be defined.

### Does bulk upload of facilities create schema automatically, if yes all that one can do while creating schema be achieved through bulk upload also?

The schema needs to be created first, before seeding the data to the registry

### What databases can be used for Registry?

The registry requires a main DB that is used as the main store for storing all data. The following DB providers can be used:

* **PostgreSQL** (`database_provider=SQLG`, the default) is the supported database. The Docker Compose setups run it, and the end-to-end tests use it.
* The other providers in the code are **experimental**: no release tests them, and some don't work as shipped.

| Provider | `database_provider` | State in Registry v2.1.0 |
| --- | --- | --- |
| Microsoft SQL Server, through Sqlg | `SQLG` with a `jdbc:sqlserver:` URL | Driver included, untested |
| Neo4j | `NEO4J` | Connects without authentication: the code passes no credentials |
| OrientDB (embedded) | `ORIENTDB` | Needs `orientdb.directory`, which `application.yml` doesn't set |
| Cassandra, through JanusGraph | `CASSANDRA` | Unlikely to start: it's configured for the `cql` backend, whose driver isn't in the build |
| TinkerGraph (in memory) | `TINKERGRAPH` | For unit tests only; data is lost on restart |

Sqlg itself supports other relational databases (such as MySQL, MariaDB, H2 and HSQLDB), but the registry build only includes the PostgreSQL and SQL Server drivers.

### The registry is throwing unauthorized issues (401) on retrieving entity. The registry throws "getaddrinfo ENOTFOUND keycloak" error.

A token's issuer must match the address the Registry knows Keycloak by (`OAUTH2_RESOURCES_0_URI`; `http://keycloak:8080` in the Docker Compose setup). From your machine, request tokens at that address while pointing the name at your machine, for example with `curl --resolve keycloak:8080:127.0.0.1 http://keycloak:8080/auth/realms/sunbird-rc/protocol/openid-connect/token ...`. See [Docker Compose Setup](/registry/install/docker-compose) and [Generate admin token](/registry/api-reference/registry/generate-admin-token).

If that doesn't resolve the problem, follow these steps.

1. Goto the registry container / docker-compose and identify the value set for `sunbird_sso_url` . Copy the value for further user.
2. Goto keycloak admin console and select the realm Ex:`sunbird rc (if no new realm was created)` and goto `Realm Settings`
3. Paste the value copied in `Frontend URL` text box
4. Click on `Save`
5. If your url is not secure / doesn't have a SSL, goto `login` tab, select `none` for `Require SSL` and click on `Save`
6. Restart the registry

### How can I create QR codes for credentials?

Attach a Handlebars template to the credential schema (the Credential Schema service's `/template` API), then fetch the credential with `Accept: text/html` or `Accept: application/pdf` and the template id. The rendered credential includes a QR code, encoded with MOSIP PixelPass: by default a link to the credential's verify endpoint, or the whole credential with `QR_TYPE=W3C_VC`. See [QR codes and rendering](/learn/standards-and-interoperability#qr-codes-and-rendering).

With the legacy signer (Signature V1), certificates are rendered by the separate certificate API service instead, from templates that use the `qrCode` Handlebars parameter.

## Ownership Section

### Can citizens be allowed to login into the registry to view and suggest updation to his registry entry?

Yes, Sunbird-RC supports “user login” and also ownership management for a schema. Hence if the registry needs to have “citizen” access; it can be enabled. Just a point to reiterate, the purpose of a registry can be non-individual centric as well (in which case, the authorized “user”, can be institutional staff roles as well).

### Can we we use single sign on? or use any other authentication?

Keycloak is the supported identity provider, and it can broker single sign-on with other identity providers (see [SSO with existing systems](/registry/identity/sso-with-existing-systems)). Other providers can be plugged in through the identity provider interface; the bundled generic and Auth0 providers are experimental. See [Identity providers](/registry/identity/identity-providers).

## Consent Section

### Is consent given individually or can be given to a group of individuals or entities?

Currently, consent is given by an individual to the entities that he/she has ownership of (i.e. to the entities which were created by him/her). Consent can be given to one or more attributes that are part of the schema.

### Can consent be revoked or made time bound or limited to some number of times?

Currently, consent can only be revoked manually. For time/count-based revocation of consent, we need to build a custom service to handle it.

## Attestation Section

### Can we have automatic verification and attestation through existing databases?

Yes, attestation can be done with an external system. We need to write the functionality to enable data exchange between these two systems.

## **Postgres Section**

### For what all purpose Postgres is used?

These services use Postgres:

1. Keycloak: users, clients, realms and their settings.
2. Registry core: all data created under the schemas.
3. Claims: all data related to attestation flows (claims).
4. The Credentials services (identity, credential schema, credential issuance): DIDs, credential schemas and templates, and issued credentials.

The registry itself supports only PostgreSQL; other databases are experimental. See [What databases can be used for Registry?](#what-databases-can-be-used-for-registry)

## Keycloak Section

### How to setup keycloak with sunbird RC and what are the prerequisites needed?

Follow the [Docker Compose Setup](/registry/install/docker-compose), which brings up Keycloak along with the other services and sets it up. What you need to run it is in [Get started](/use/getting-started).\
The following keycloak configurations need to be configured in SB-RC.

These are the `sunbird_sso_*` settings of the `registry` service in the Docker Compose setup's [docker-compose.yml]({{repo-url}}/public/examples/registry/docker-compose.yml).

### How to enable password based login in keycloak instead of otp based login?

The Sunbird RC Keycloak image adds a custom SPI and the `sunbird-rc` login theme for OTP-based login, and the `registry-frontend` client uses that theme. For password-based login, change the theme:

1. Log in to the Keycloak admin console.
2. Go to `Clients` > `registry-frontend`.
3. Select `keycloak` in the `Login Theme` option.
4. Save the changes.

The realm's browser flow is already `browser` in the Docker Compose setup. If yours was changed, set it back under `Authentication` > `Bindings` > `Browser Flow`.

### How to fix the "401 unauthorized code" error when authentication enabled and providing the correct token?

Check what url host being used to generate a token

* If you are not using [http://keycloak:8080/auth](http://keycloak:8080/auth) then follow these steps -
  1. Change the keycloak frontend url using keycloak UI
  2. Login to the keycloak UI
  3. Select the realm - default `sunbird-rc`
  4. Go to `General Settings`
  5. Check for the field `frontend url`
  6. i.e., if you want to use `http://localhost:8080/auth` to generate token then set this value
  7. Recreate the registry container
  8. Regenerate a new token and use.
* If you have fixed point 2, then check if the client credentials are valid -
  1. Login to keycloak UI and select the realm
  2. Go to `Credentials` tab
  3. Regenerate the secret and copy
  4. Use them as keycloak secret in the registry
  5. Env Variable exposed in docker-compose.yml is `KEYCLOAK_SECRET` which can be set in .env file and recreate the registry container

### How to fix the `Role creation exception` error in registry logs?

In the registry, while creating/inviting an entity it throws/returns an error mentioning `Role creation exception`. This could be because `admin-api,` the client which is configured for the registry does not have the required roles. The below steps need to be configured for the same.

1. Goto keycloak admin console ([http://keycloak-host/auth/](http://keycloak-host/auth/)
2. Login admin credentials
3. Goto `clients` tab in configure section on the left
4. Click on `admin-api` client and goto `Service Account Roles` tab
5. In `Client roles` drop-down, select `realm-management`
6. Make sure `manage-realm` is present `Assigned Roles` section
7. If not select `manage-realm` from `Available Roles` section and click on `Add selected`
8. Restart the registry service

## Identity Service Section

### How to fix 'The database schema is not empty. Read more about how to baseline an existing production database' error?

Follow the steps [here](https://www.prisma.io/docs/orm/prisma-migrate/workflows/baselining) in prisma documentation to initialise the migration with empty migration. Then restart the identity service. Or start from an empty database; Docker Compose starts the services in the right order.

## Frontend Section

### How to resolve CORS errors on local development environment?

For the Sunbird RC UI (`sunbird-rc-ui`, a separate, older reference UI that is not part of the current releases), see its [FAQs](https://github.com/Sunbird-RC/sunbird-rc-ui#faqs).


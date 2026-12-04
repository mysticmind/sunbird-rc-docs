---
title: "Open source attributions"
description: "The open-source software Sunbird RC is built with and runs on, and their licences."
---

# Open source attributions

Sunbird RC is an independently usable digital building block, and part of the [Sunbird](https://sunbird.org/) open-source initiative. It is built with, and runs on, the open-source software below. The list covers **Registry {{version:registry}}** and **Credentials {{version:credentials}}**: the services in [`sunbird-rc-core`](https://github.com/Sunbird-RC/sunbird-rc-core), the components their Docker Compose setups run, and the other Sunbird RC images they use. It names the main components and direct dependencies, not every transitive one.

Licences are for the versions these releases use; some projects have since changed theirs (see the notes).

## Platform components

What a deployment runs alongside the Sunbird RC services.

| Software | Used for | Licence |
| --- | --- | --- |
| [PostgreSQL](https://www.postgresql.org/) | The database for every service | [PostgreSQL](https://spdx.org/licenses/PostgreSQL.html) |
| [Keycloak](https://www.keycloak.org/) 14 | Sign-in and access tokens | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [HashiCorp Vault](https://www.vaultproject.io/) 1.13.3 | Issuers' private keys (Credentials) | [MPL-2.0](https://spdx.org/licenses/MPL-2.0.html) (releases from 1.15 are under the BUSL-1.1) |
| [Elasticsearch](https://www.elastic.co/elasticsearch) 6.8.23 | Optional search index | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) for the open-source code; the default distribution image includes features under the [Elastic License](https://www.elastic.co/licensing/elastic-license) |
| [Redis](https://redis.io/) | Optional cache and OID4VC session store | Redis 8: [AGPL-3.0](https://spdx.org/licenses/AGPL-3.0-only.html), RSALv2 or SSPLv1, at your choice (Redis 7.2 and earlier: BSD-3-Clause) |
| [Apache Kafka](https://kafka.apache.org/) | Optional asynchronous processing and events | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [ClickHouse](https://clickhouse.com/) | Optional events store for the Metrics service | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [MinIO](https://min.io/) | Optional file storage | [AGPL-3.0](https://spdx.org/licenses/AGPL-3.0-only.html) |
| [nginx](https://nginx.org/) | Reverse proxy and HTTPS (the `sunbird-rc-nginx` image) | [BSD-2-Clause](https://spdx.org/licenses/BSD-2-Clause.html) |
| [Docker](https://www.docker.com/) and [Docker Compose](https://docs.docker.com/compose/) | Running all of the above | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |

## Languages and frameworks

| Software | Used for | Licence |
| --- | --- | --- |
| [OpenJDK](https://openjdk.org/) (Java 11, Eclipse Temurin images) | Registry and Claims | [GPL-2.0 with Classpath Exception](https://spdx.org/licenses/GPL-2.0-with-classpath-exception.html) |
| Java 8 (the `frolvlad/alpine-java:jdk8-slim` base image) | ID generation and encryption services | See the base image (Oracle Java SE 8) |
| [Spring Framework](https://spring.io/projects/spring-framework) and [Spring Boot](https://spring.io/projects/spring-boot) | The Java services | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Apache Tomcat](https://tomcat.apache.org/) | Web server embedded in the Java services | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Node.js](https://nodejs.org/) | Identity, Credential Schema, Credential Issuance and OID4VC services | [MIT](https://spdx.org/licenses/MIT.html) |
| [NestJS](https://nestjs.com/), [Fastify](https://fastify.dev/) and [Express](https://expressjs.com/) | The Node.js services | [MIT](https://spdx.org/licenses/MIT.html) |
| [Prisma](https://www.prisma.io/) | Database access in the Node.js services | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Go](https://go.dev/) | Notification and Metrics services | [BSD-3-Clause](https://spdx.org/licenses/BSD-3-Clause.html) |
| [Angular](https://angular.dev/) | The Sunbird RC UI ([`sunbird-rc-ui`](https://github.com/Sunbird-RC/sunbird-rc-ui)), a separate, older reference UI not part of the current releases | [MIT](https://spdx.org/licenses/MIT.html) |

## Registry libraries (Java)

| Library | Used for | Licence |
| --- | --- | --- |
| [Apache TinkerPop](https://tinkerpop.apache.org/) | Graph API over the database | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Sqlg](https://github.com/pietermartin/sqlg) | TinkerPop on PostgreSQL | [MIT](https://spdx.org/licenses/MIT.html) |
| [JanusGraph](https://janusgraph.org/), [Neo4j Java driver](https://github.com/neo4j/neo4j-java-driver), [OrientDB](https://orientdb.org/) | Experimental database providers | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Akka](https://akka.io/) 2.5 | Actors for background work | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) (Akka 2.7 and later: BUSL-1.1) |
| [Drools](https://www.drools.org/) | Rules in attestation workflows | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Flyway](https://github.com/flyway/flyway) | Database migrations | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Everit JSON Schema](https://github.com/everit-org/json-schema) | Validating records against schemas | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Jackson](https://github.com/FasterXML/jackson), [Gson](https://github.com/google/gson), [JSONPath](https://github.com/json-path/JsonPath), [zjsonpatch](https://github.com/flipkart-incubator/zjsonpatch) | JSON handling | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [JSONLD-Java](https://github.com/jsonld-java/jsonld-java) | JSON-LD | [BSD-3-Clause](https://spdx.org/licenses/BSD-3-Clause.html) |
| [Handlebars.java](https://github.com/jknack/handlebars.java) | Templates | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Guava](https://github.com/google/guava), [Apache Commons](https://commons.apache.org/), [Apache Groovy](https://groovy-lang.org/) | General utilities and expressions | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Keycloak adapters](https://www.keycloak.org/), [JJWT](https://github.com/jwtk/jjwt), [Spring Security](https://spring.io/projects/spring-security) | Authentication | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Auth0 Java SDK](https://github.com/auth0/auth0-java) | The Auth0 identity provider option | [MIT](https://spdx.org/licenses/MIT.html) |
| [JJWT](https://github.com/jwtk/jjwt) | Tokens | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Bouncy Castle](https://www.bouncycastle.org/) | Cryptography | [MIT](https://spdx.org/licenses/MIT.html) |
| [Elasticsearch Java client](https://www.elastic.co/guide/en/elasticsearch/client/java-rest/current/index.html), [Spring for Apache Kafka](https://spring.io/projects/spring-kafka) | Search and events | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Jedis](https://github.com/redis/jedis) | Redis client | [MIT](https://spdx.org/licenses/MIT.html) |
| [MinIO Java SDK](https://github.com/minio/minio-java), [AWS SDK for Java](https://aws.amazon.com/sdk-for-java/) | File storage | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [PostgreSQL JDBC driver](https://jdbc.postgresql.org/) | Database driver | [BSD-2-Clause](https://spdx.org/licenses/BSD-2-Clause.html) |
| [Microsoft JDBC Driver for SQL Server](https://github.com/microsoft/mssql-jdbc) | Experimental database driver | [MIT](https://spdx.org/licenses/MIT.html) |
| [OkHttp](https://square.github.io/okhttp/), [Apache HttpComponents](https://hc.apache.org/), [RESTEasy](https://resteasy.dev/) | HTTP clients | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Swagger](https://swagger.io/) | API description | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [SLF4J](https://www.slf4j.org/) | Logging | [MIT](https://spdx.org/licenses/MIT.html) |
| [Perf4J](https://github.com/perf4j/perf4j) | Performance logging | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [Project Lombok](https://projectlombok.org/) | Code generation at build time | [MIT](https://spdx.org/licenses/MIT.html) |
| [DIGIT](https://github.com/egovernments/DIGIT-OSS) | The ID generation service is based on DIGIT's | [MIT](https://spdx.org/licenses/MIT.html) |

## Credentials libraries (Node.js)

| Library | Used for | Licence |
| --- | --- | --- |
| [Digital Bazaar](https://github.com/digitalbazaar) `vc`, `jsonld-signatures`, Ed25519 2018 and 2020 suites and keys, `crypto-ld`, [jsonld.js](https://github.com/digitalbazaar/jsonld.js) | Signing and verifying `ldp_vc` credentials | [BSD-3-Clause](https://spdx.org/licenses/BSD-3-Clause.html) |
| [did-resolver](https://github.com/decentralized-identity/did-resolver), [web-did-resolver](https://github.com/decentralized-identity/web-did-resolver) | Resolving DIDs | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [did-jwt-vc](https://github.com/decentralized-identity/did-jwt-vc) | JWT credentials | [ISC](https://spdx.org/licenses/ISC.html) |
| [jose](https://github.com/panva/jose) | JWT and JWS for `jwt_vc_json`, `vc+sd-jwt` and OID4VC | [MIT](https://spdx.org/licenses/MIT.html) |
| [@auth0/mdl](https://github.com/auth0-lab/mdl) | `mso_mdoc` credentials | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [@peculiar/x509](https://github.com/PeculiarVentures/x509) | Certificates for `mso_mdoc` | [MIT](https://spdx.org/licenses/MIT.html) |
| [bitstring](https://github.com/techsavvyash/bitstring) | Revocation status lists | [BSD-3-Clause](https://spdx.org/licenses/BSD-3-Clause.html) |
| [Ajv](https://ajv.js.org/) | Validating credential schemas | [MIT](https://spdx.org/licenses/MIT.html) |
| [Handlebars](https://handlebarsjs.com/) | Credential templates | [MIT](https://spdx.org/licenses/MIT.html) |
| [wkhtmltopdf](https://wkhtmltopdf.org/) | Rendering credentials as PDF (the program is in the Credential Issuance image) | [LGPL-3.0](https://spdx.org/licenses/LGPL-3.0-only.html) |
| [node-qrcode](https://github.com/soldair/node-qrcode) | QR codes | [MIT](https://spdx.org/licenses/MIT.html) |
| [PixelPass](https://github.com/mosip/pixelpass) (MOSIP) | Encoding credentials in QR codes | [MPL-2.0](https://spdx.org/licenses/MPL-2.0.html) |
| [hashi-vault-js](https://github.com/rod4n4m1/hashi-vault-js) | Vault client | [MIT](https://spdx.org/licenses/MIT.html) |
| [ioredis](https://github.com/redis/ioredis) | Redis client (OID4VC sessions) | [MIT](https://spdx.org/licenses/MIT.html) |
| [Passport](https://www.passportjs.org/) | Authentication | [MIT](https://spdx.org/licenses/MIT.html) |

## Go libraries (Notification and Metrics services)

| Library | Licence |
| --- | --- |
| [go-openapi](https://github.com/go-openapi), [clickhouse-go](https://github.com/ClickHouse/clickhouse-go), [confluent-kafka-go](https://github.com/confluentinc/confluent-kafka-go) | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [logrus](https://github.com/sirupsen/logrus), [resty](https://github.com/go-resty/resty), [kafka-go](https://github.com/segmentio/kafka-go), [gocron](https://github.com/go-co-op/gocron), [configor](https://github.com/jinzhu/configor), [golang-jwt](https://github.com/golang-jwt/jwt) | [MIT](https://spdx.org/licenses/MIT.html) |
| [go-redis](https://github.com/redis/go-redis) | [BSD-2-Clause](https://spdx.org/licenses/BSD-2-Clause.html) |
| [go-flags](https://github.com/jessevdk/go-flags) | [BSD-3-Clause](https://spdx.org/licenses/BSD-3-Clause.html) |

## Other Sunbird RC services

From [`auxillary-services`](https://github.com/Sunbird-RC/auxillary-services): the certificate signer (Signature V1, legacy), the certificate API and the verification UI.

| Library | Used in | Licence |
| --- | --- | --- |
| [mustache.js](https://github.com/janl/mustache.js), [Ramda](https://ramdajs.com/) | Certificate signer | [MIT](https://spdx.org/licenses/MIT.html) |
| [Puppeteer](https://pptr.dev/) | Certificate API | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [JSZip](https://stuk.github.io/jszip/) | Certificate API, verification UI | [MIT](https://spdx.org/licenses/MIT.html) or [GPL-3.0](https://spdx.org/licenses/GPL-3.0-or-later.html), at your choice |
| [React](https://react.dev/) | Verification UI | [MIT](https://spdx.org/licenses/MIT.html) |

## Testing

| Library | Licence |
| --- | --- |
| [Karate](https://github.com/karatelabs/karate), [Cucumber-JVM](https://github.com/cucumber/cucumber-jvm), [Mockito](https://site.mockito.org/) | [MIT](https://spdx.org/licenses/MIT.html) |
| [PowerMock](https://github.com/powermock/powermock) | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| [JUnit](https://junit.org/) | [EPL-2.0](https://spdx.org/licenses/EPL-2.0.html) (JUnit 5), [EPL-1.0](https://spdx.org/licenses/EPL-1.0.html) (JUnit 4) |

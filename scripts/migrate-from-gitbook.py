"""One-off migration of the live rc.sunbird.org GitBook site into this VitePress repo.

Usage: python3 scripts/migrate-from-gitbook.py <work_dir> <repo_root> [--fetch]
  --fetch  download llms.txt, every page's Markdown export and the OpenAPI specs into <work_dir> first
  work_dir then holds llms_.txt, raw/<page>.md and openapi/*.yaml

Rerun it only while GitBook is still being edited; after the switch, edit the Markdown here.
"""
import hashlib, html, json, re, shutil, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

LIVE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
SITE = "https://rc.sunbird.org"


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read()


if "--fetch" in sys.argv:
    LIVE.mkdir(parents=True, exist_ok=True)
    llms = _get(SITE + "/llms.txt").decode()
    (LIVE / "llms_.txt").write_text(llms)
    for u in re.findall(r"\((https://rc\.sunbird\.org/[^)]+\.md)\)", llms):
        dest = LIVE / "raw" / u[len(SITE) + 1:]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(_get(u))
        time.sleep(0.2)
    (LIVE / "openapi").mkdir(exist_ok=True)
    for name in ("issue-api", "identity-api", "schema-api"):
        (LIVE / "openapi" / f"{name}.yaml").write_bytes(_get(
            f"https://raw.githubusercontent.com/Sunbird-RC/sunbird-rc-core/main/api-documentation/{name}.yaml"))
IMG_DIR = OUT / "public" / "images"
MEDIA_DIR = OUT / "public" / "media"
report = {"images": 0, "media": 0, "blocks": {}, "unhandled": []}

# ---------------------------------------------------------------- page list from llms.txt
pages, space = [], None
for line in (LIVE / "llms_.txt").read_text().splitlines():
    if line.startswith("## "):
        space = line[3:].strip()
        continue
    m = re.match(r"- \[(.+?)\]\((https://rc\.sunbird\.org/(.+?)\.md)\)(?::\s*(.*))?$", line)
    if m:
        pages.append(dict(space=space, title=m.group(1), path=m.group(3), desc=(m.group(4) or "").strip()))
# GitBook editors strike through a page title (~Title~) to mark a dead or placeholder page.
# Those pages hold only internal notes, so they are not migrated; they are listed for follow-up.
skipped = [p for p in pages if re.fullmatch(r"~.+~", p["title"])]
pages = [p for p in pages if p not in skipped]
for p in skipped:
    stale = OUT / (p["path"] + ".md")
    if stale.exists():
        stale.unlink()  # from an earlier run
# Pages whose content was moved by hand into the home page (index.md); edit it there, not on GitBook.
MERGED_INTO_HOME = {"learn/welcome-aboard"}
for p in [p for p in pages if p["path"] in MERGED_INTO_HOME]:
    stale = OUT / (p["path"] + ".md")
    if stale.exists():
        stale.unlink()
pages = [p for p in pages if p["path"] not in MERGED_INTO_HOME]
report["not_migrated"] = [f'{p["title"].strip("~")} ({p["path"]})' for p in skipped]
print(len(pages), "pages,", len(skipped), "placeholder pages skipped")


# ---------------------------------------------------------------- downloads
def fetch(url, dest_dir, kind):
    url = url.replace("&#x26;", "&").replace("&amp;", "&")
    parsed = urllib.parse.urlparse(url)
    path = urllib.parse.unquote(urllib.parse.unquote(parsed.path))
    name = path.rsplit("/", 1)[-1] or "file"
    stem, _, ext = name.rpartition(".")
    if not stem:
        stem, ext = name, "png"
    stem = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-") or "file"
    h = hashlib.sha1(url.split("?")[0].encode()).hexdigest()[:8]
    fname = f"{stem}-{h}.{ext.lower()}"
    dest = dest_dir / fname
    if not dest.exists():
        dest_dir.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        for attempt in range(3):
            try:
                dest.write_bytes(urllib.request.urlopen(req, timeout=120).read())
                report[kind] += 1
                break
            except Exception as e:  # noqa
                if attempt == 2:
                    report["unhandled"].append(f"download failed {url}: {e}")
                    return url
                time.sleep(2)
    return f"/{dest_dir.name}/{fname}"


GB = r"https://(?:content\.gitbook\.com|files\.gitbook\.com|[0-9]+-files\.gitbook\.io|rc\.sunbird\.org/~gitbook/image)"


# Corrections to mistakes in the live GitBook content: page path -> [(wrong, right)]
# Page titles that read better than GitBook's (keyed by GitBook path); the page heading is fixed in CONTENT_FIXES
TITLE_OVERRIDES = {
    "learn/readme/what-sunbird-rc-is-and-what-its-not": "What you get and what you build",
}

CONTENT_FIXES = {
    # a scope page: say plainly what it covers instead of "what it is and what it's not?"
    "learn/readme/what-sunbird-rc-is-and-what-its-not": [
        ("# What Sunbird RC is and what it's not?", "# What you get and what you build"),
        ("## What Sunbird RC is not", "## What you build or bring"),
        ("## What Sunbird RC is\n", "## What you get\n"),
    ],
    "learn/readme": [
        ("[What Sunbird RC is and what it's not](", "[What you get and what you build]("),
    ],
    "credentials/technical-overview/high-level-architecture": [
        # The expandable sections become headings (html_to_markdown), so there is nothing to expand
        (" Expand each to learn what it does.", ""),
        # the hand-drawn component diagram (an image with tiny text), redrawn as Mermaid: sharp, themed, editable
        ('<figure><img src="/images/component-85b96f5b.png" alt=""><figcaption></figcaption></figure>',
         """```mermaid
flowchart TB
    Ingress[Ingress]
    subgraph Core["Core credentialling services"]
        OID4VC[oid4vc-service]
        Creds[Credentials service]
        Identity[Identity service]
        Schema[Credential schema service]
    end
    subgraph Aux["Auxiliary services"]
        Vault[HashiCorp Vault]
        Redis[Redis]
    end
    IssuanceDB[(Credential issuance DB)]
    IdentityDB[(Identity service DB)]
    SchemaDB[(Credential schema DB)]

    Ingress --> OID4VC
    Ingress --> Creds
    Ingress --> Identity
    Ingress --> Schema
    OID4VC --> Creds
    OID4VC --> Identity
    OID4VC --> Schema
    OID4VC --> Redis
    Creds --> Identity
    Creds --> IssuanceDB
    Identity --> Schema
    Identity --> Vault
    Identity --> IdentityDB
    Schema --> SchemaDB

    classDef ingress fill:#fcd9d9,stroke:#c0504d,color:#1d1d1f
    classDef core fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef aux fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f
    classDef db fill:#fbeaa5,stroke:#b8962e,color:#1d1d1f
    class Ingress ingress
    class OID4VC,Creds,Identity,Schema core
    class Vault,Redis aux
    class IssuanceDB,IdentityDB,SchemaDB db
```

<DiagramKey keys=\"ingress: Entry point, core: Core credentialling services, scale: Auxiliary services, db: Databases\" />"""),
        # the Direct API flow sequence diagram (an image), redrawn as Mermaid with the same steps, arrows and wording
        ('<figure><img src="/images/credential-sequence-1-4c1b8440.png" alt=""><figcaption></figcaption></figure>',
         """```mermaid
sequenceDiagram
    autonumber
    actor Caller as Calling System
    participant Identity as Identity Service
    participant Schema as Credential Schema
    participant Issuance as Credential Issuance Service
    participant Vault as Hashicorp Vault
    participant DB as Database

    loop Creating an Issuer Identity
        Caller->>+Identity: Create an Identity<br/>for the Issuer
        Identity->>Identity: Generate Public and Private Key<br/>for an identity
        Identity-->>Vault: Persist the Key Pair<br/>into the vault
        Identity-->>DB: Persist into the database
        Identity-->>-Caller: Returns a DID compliant<br/>Identity
        Note over Caller,Identity: The DID document contains<br/>Identity metadata with<br/>the associated public key
    end

    loop Creating a credential Schema and template for presentation
        Caller->>+Schema: Create Schema
        Schema->>+Identity: Create an identity<br/>for the schema
        Identity->>Identity: Generate a Key Pair
        Identity-->>Vault: Persist Key Pair to Vault
        Identity-->DB: Persist Identity in database
        Identity-->>-Schema: Return DID compliant Identifier
        Schema-->DB: Persist Schema into Database
        Schema-->>-Caller: Return schema Identifier
        Caller->>+Schema: Add template to schema
        Schema-->>DB: Add Template to Schema
        Schema-->>-Caller: Return status
        Note over Caller,Schema: Credential Schema creation is mandatory for Credential Issuance.<br/>The payload for the credential is validated against the credential schema.<br/>The payload is transformed into the View Template.
    end

    loop Generating a Verifiable Credential
        Caller->>+Issuance: Request to Issue a credential
        Issuance-->>+Schema: Request to Retrieve associated credential schema
        Schema-->>-Issuance: Retrieve associated schema
        Issuance->>+Identity: Request Issuer Identity
        Identity->>+Vault: Request Keys for Issuer
        Vault->>-Identity: Retrieve Keys for Issuer
        Identity-->>-Issuance: Retrieve Issuer DID with Keys
        Issuance->>Issuance: Validate payload against Schema<br/>and convert to JSON-LD W3C-VC data model
        Issuance->>Issuance: Sign payload and add proof
        Issuance-->>-Caller: Issue W3C compliant Verifiable Credentials
    end

    loop Verify a Sunbird-RC issued Verifiable Credential
        Caller->>+Issuance: Request to verify a Verifiable Credential
        Issuance->>+Identity: Request to retrieve the DID document for the issuer
        Identity-->>Vault: Retrieve public Key of the Issuer
        Identity-->>-Issuance: DID Document of the issuer including the public key
        Issuance->>Issuance: Validate the proof section of the VC<br/>using Issuer's public key
        Issuance->>Issuance: Validate against revocation list
        Issuance-->>-Caller: Respond with the Verification status
    end
```"""),
        # the OID4VC / VP wallet flow sequence diagram (an image), redrawn as Mermaid with the same steps, arrows and wording
        ('<figure><img src="/images/sequence-diagram-oid4vc-51eb5717.png" alt=""><figcaption></figcaption></figure>',
         """```mermaid
sequenceDiagram
    autonumber
    actor Caller as Calling System<br/>(Issuer/Verifier)
    participant Wallet
    participant Identity as Identity Service
    participant Schema as Credential Schema
    participant Creds as Credentials Service
    participant OID4VC as OID4VC Service
    participant Vault as Hashicorp Vault
    participant Database@{ "type" : "database" }

    loop Creating an Issuer Identity
        Caller->>+Identity: Create an Identity<br/>for the Issuer
        Identity->>Identity: Generate Public and Private Key<br/>for an identity
        Identity-->>Vault: Persist the Key Pair<br/>into the vault
        Identity-->>Database: Persist into the database
        Identity-->>-Caller: Returns a DID compliant<br/>Identity
    end

    loop Creating a credential Schema with OID4VCI config
        Caller->>+Schema: Create Schema<br/>(formats, vct, display, mdoc config)
        Schema->>+Identity: Create an identity<br/>for the schema author
        Identity->>Identity: Generate a Key Pair
        Identity-->>Vault: Persist Key Pair to Vault
        Identity-->>Database: Persist Identity in database
        Identity-->>-Schema: Return DID compliant Identifier
        Schema-->>Database: Persist Schema + oid4vciConfig into Database
        Schema-->>-Caller: Return schema Identifier
    end
    Note over Caller,Schema: oid4vciConfig (formats, vct, mdoc docType/namespace,<br/>renderMethod) drives what OID4VC Service later<br/>publishes in its issuer metadata.

    Note over Caller,Database: OID4VCI: Credential Issuance
    Wallet->>+OID4VC: GET /oid4vc/.well-known/openid-credential-issuer
    OID4VC->>+Schema: Request OID4VCI-enabled<br/>schema configs
    Schema-->>-OID4VC: Return schema configs<br/>(formats, vct, display)
    OID4VC-->>-Wallet: credential_configurations_supported

    loop Generating a Verifiable Credential
        Caller->>+OID4VC: POST /oid4vc/offer<br/>(credential_configuration_id, claims)
        OID4VC->>+Schema: Resolve credential config<br/>by schemaId
        Schema-->>-OID4VC: Return config + issuer DID
        OID4VC->>OID4VC: Create offer session<br/>(pre-authorized_code)
        OID4VC-->>-Caller: credential_offer_uri / qr_data
        Caller-->>Wallet: Present offer QR / deep link
        Wallet->>+OID4VC: GET /oid4vc/offer/:id
        OID4VC-->>-Wallet: credential_offer<br/>(grants: pre-authorized_code)
        Wallet->>+OID4VC: POST /oid4vc/token<br/>(pre-authorized_code)
        OID4VC->>OID4VC: Validate + consume code,<br/>mint access_token + c_nonce
        OID4VC-->>-Wallet: access_token, c_nonce
        Wallet->>Wallet: Generate key pair,<br/>build proof-of-possession JWT (c_nonce)
        Wallet->>+OID4VC: POST /oid4vc/credential<br/>(access_token, proof.jwt)
        OID4VC->>OID4VC: Verify PoP proof + nonce
        OID4VC->>+Creds: Request to issue credential<br/>(claims, schemaId, format, holder key)
        Creds->>+Identity: Request Issuer Identity / Keys
        Identity->>+Vault: Request Keys for Issuer
        Vault->>-Identity: Retrieve Keys for Issuer
        Identity-->>-Creds: Retrieve Issuer DID with Keys
        Creds->>Creds: Validate payload against Schema<br/>and convert to JSON-LD / SD-JWT / mdoc
        Creds->>Creds: Sign payload and add proof<br/>(binds holder key via cnf)
        Creds-->>-OID4VC: Signed Verifiable Credential
        OID4VC-->>-Wallet: Issue W3C / SD-JWT / mdoc<br/>Verifiable Credential + new c_nonce
    end
    Note over Wallet,OID4VC: Deferred issuance: if the credential is not yet ready,<br/>/oid4vc/credential returns a transaction_id instead#59; the<br/>Wallet polls POST /oid4vc/deferred until issuance completes.

    Note over Caller,Database: OID4VP: Credential Presentation
    loop Verify a Sunbird-RC issued Verifiable Credential
        Caller->>+OID4VC: POST /vp/request<br/>(dcql_query)
        OID4VC->>+Identity: Sign request object (JAR)<br/>with verifier DID
        Identity-->>-OID4VC: Signed JWS
        OID4VC->>OID4VC: Create VP transaction<br/>(nonce, state)
        OID4VC-->>-Caller: transaction_id, request_uri, qr_data
        Caller-->>Wallet: Present verification QR / deep link
        Wallet->>+OID4VC: GET /vp/request-object/:id
        OID4VC-->>-Wallet: Signed/unsigned request object<br/>(dcql_query)
        Wallet->>Wallet: Select matching credential(s),<br/>build vp_token + holder binding proof
        Wallet->>+OID4VC: POST /vp/response<br/>(vp_token, state)
        OID4VC->>OID4VC: Validate client_id/response_uri,<br/>nonce, audience
        OID4VC->>+Creds: Verify embedded credential(s)<br/>(signature, revocation, holder binding)
        Creds->>+Identity: Resolve Issuer DID Document<br/>/ public key
        Identity-->>-Creds: DID Document with public key
        Creds->>Creds: Validate proof against<br/>Issuer's public key
        Creds->>Creds: Validate against revocation list
        Creds-->>-OID4VC: Verification checks result
        OID4VC->>OID4VC: Evaluate DCQL match,<br/>store verified result
        OID4VC-->>-Wallet: status: ok
        Caller->>+OID4VC: GET /vp/status/:id
        OID4VC-->>-Caller: Verification status + disclosed claims
    end
```"""),
    ],
    "credentials/technical-overview/tech-stack-and-requirements": [
        # the layered architecture image, redrawn as a Mermaid block diagram: sharp, themed, editable
        ('<figure><img src="/images/architecture-rc-a800f0a0.png" alt=""><figcaption></figcaption></figure>',
         """```mermaid
block-beta
    columns 5
    Mobile["Mobile app"]
    block:Web:4
        columns 4
        WebTitle["Web portal"]:4
        CoreUI["Sunbird RC Core UI"] Overrides["UI overrides"] Keycloak["Keycloak theme"] CustomUI["Custom UI"]
    end
    API["REST APIs"]:5
    RC["Sunbird RC"]:5
    classDef title fill:none,stroke:none,font-weight:bold
    classDef box fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef api fill:#fcd9d9,stroke:#c0504d,color:#1d1d1f,font-weight:bold
    classDef rc fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f,font-weight:bold
    class WebTitle title
    class Mobile,CoreUI,Overrides,Keycloak,CustomUI box
    class API api
    class RC rc
```"""),
    ],
    "registry/technical-overview/infrastructure-requirements": [
        # the same layered architecture image as the credentials page, redrawn as the same Mermaid block diagram
        ('<figure><img src="/images/architecture-rc-8bbf6d56.png" alt=""><figcaption></figcaption></figure>',
         """```mermaid
block-beta
    columns 5
    Mobile["Mobile app"]
    block:Web:4
        columns 4
        WebTitle["Web portal"]:4
        CoreUI["Sunbird RC Core UI"] Overrides["UI overrides"] Keycloak["Keycloak theme"] CustomUI["Custom UI"]
    end
    API["REST APIs"]:5
    RC["Sunbird RC"]:5
    classDef title fill:none,stroke:none,font-weight:bold
    classDef box fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef api fill:#fcd9d9,stroke:#c0504d,color:#1d1d1f,font-weight:bold
    classDef rc fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f,font-weight:bold
    class WebTitle title
    class Mobile,CoreUI,Overrides,Keycloak,CustomUI box
    class API api
    class RC rc
```"""),
    ],
    "registry/technical-overview/high-level-architecture": [
        # the hand-drawn architecture diagram, redrawn as Mermaid; its colour legend becomes labelled groups
        ('<figure><img src="/images/high-level-diagram-registry-f0e7bdd7.png" alt=""><figcaption><p>High Level Architecture Diagram</p></figcaption></figure>',
         """```mermaid
flowchart LR
    Keycloak["OIDC auth / OAuth2 authz<br/>(Keycloak)"]
    subgraph Core["Core services"]
        Registry[Core registry]
        Claims[Claims service]
    end
    subgraph Aux["Auxiliary services"]
        IDGen[ID Gen service]
        Encryption[Encryption service]
        Notification[Notification service]
        Metrics[Metrics service]
    end
    subgraph Scale["Scalability"]
        Elastic[Elasticsearch]
        Kafka[Kafka]
    end
    subgraph Stores["Data stores"]
        Database[(Database)]
        Datastore[("Events datastore<br/>(ClickHouse)")]
    end

    Keycloak <--> Registry
    Registry <--> Claims
    Registry <--> IDGen
    Registry <--> Encryption
    Registry --> Notification
    Registry --> Metrics
    Registry <--> Elastic
    Registry <--> Kafka
    Registry <--> Database
    Metrics --> Datastore

    classDef core fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef aux fill:#ebe0f5,stroke:#8a63b0,color:#1d1d1f
    classDef scale fill:#d9f2d9,stroke:#3f8f3f,color:#1d1d1f
    classDef db fill:#fbeaa5,stroke:#b8962e,color:#1d1d1f
    class Registry,Claims core
    class Keycloak,IDGen,Encryption,Notification,Metrics aux
    class Elastic,Kafka scale
    class Database,Datastore db
```

<DiagramKey keys=\"core: Core services, aux: Auxiliary services, scale: Scalability, db: Data stores\" />"""),
    ],
    "registry/technical-overview/technical-specification-draft": [
        # the workflow diagram (a screenshot), redrawn as Mermaid with the same boxes, labels and arrows
        ('![](/images/screenshot-2021-09-09-at-3-46-52-pm-289047bf.png)',
         """```mermaid
flowchart LR
    Register(Register) --> Draft(Draft)
    Draft --> Claim(Claim)
    Claim --> Attest(Attest)
    Attest --> Attest2(Attest)
    Attest2 --> Draft
    Attest --> Artefact(Digitally<br/>Verifiable<br/>Artefact)
    Artefact --> Retired(Retired /<br/>expired)

    classDef step fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    class Register,Draft,Claim,Attest,Attest2,Artefact,Retired step
```"""),
        # the consent authentication flow (a screenshot with unlabelled numbered arrows), redrawn as a Mermaid
        # sequence diagram; the step labels follow the partner API in sunbird-rc-core (getEntityWithConsent)
        ('![](/images/screenshot-2021-09-09-at-3-48-47-pm-1f1d6e72.png)',
         """```mermaid
%%{init: {"sequence": {"messageAlign": "left"}}}%%
sequenceDiagram
    autonumber
    actor User
    participant App as Application
    participant Registry

    User->>App: Open the application
    App-->>Registry: Redirect the user to the registry<br/>with the requested scopes
    User->>Registry: Sign in and approve the<br/>attributes to share
    Registry-->>App: Redirect back with a token<br/>carrying the consented scopes
    App->>Registry: GET /partner/api/v1/{entityName}<br/>with the token
    Registry-->>App: Only the attributes<br/>the user consented to
```"""),
    ],
    "help/comprehensive-overview-electronic-registries-and-verifiable-credentials/verifiable-credentials/what-are-the-key-roles-in-verifiable-credentials": [
        # the W3C roles diagram (an image), redrawn as Mermaid with the same roles, arrows and labels; credit kept
        ('<figure><img src="/images/image-1-1-1-1-1-49d0995f.png" alt=""><figcaption><p>Daniel H Hardman, CC BY-SA 4.0 <a href="https://creativecommons.org/licenses/by-sa/4.0">https://creativecommons.org/licenses/by-sa/4.0</a>, via Wikimedia Commons</p></figcaption></figure>',
         """```mermaid
%%{init: {"flowchart": {"wrappingWidth": 300}}}%%
flowchart LR
    Issuer[\"<b>Issuer</b><br/>digitally signs<br/>attestations; packages<br/>and gives credentials<br/>to the Holder\"]
    Holder[\"<b>Holder</b><br/>manages credentials;<br/>uses them to create<br/>presentations of proof<br/>for Verifiers\"]
    Verifier[\"<b>Verifier</b><br/>requests proof;<br/>verifies that issuer<br/>attestations satisfy<br/>requirements\"]
    VDR[(\"Verifiable<br/>Data Registry\")]

    Issuer -- issue --> Holder
    Holder -- present --> Verifier
    Issuer -. write .-> VDR
    VDR -. read .-> Verifier

    classDef role fill:#dbe8f6,stroke:#4a7bab,color:#1d1d1f
    classDef registry fill:#fbeaa5,stroke:#b8962e,color:#1d1d1f
    class Issuer,Holder,Verifier role
    class VDR registry
```

*Adapted from a diagram by Daniel H Hardman, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0), via Wikimedia Commons*"""),
    ],
    "help/comprehensive-overview-electronic-registries-and-verifiable-credentials/electronic-registries/evolution-electronic-registries": [
        # the isometric staircase illustration of the four registry types, rebuilt as a themed component
        # with the same eras, types and wording
        ('<figure><img src="/images/evaluation-b77a8c91.png" alt=""><figcaption></figcaption></figure>', '<RegistryEvolution />'),
    ],
    "help/comprehensive-overview-electronic-registries-and-verifiable-credentials/verifiable-credentials/what-are-the-benefits-of-verifiable-credentials": [
        # the benefits slide (an image), rebuilt as a themed grid with the same eight benefits
        ('<figure><img src="/images/artboard-7-1-703a2766.png" alt=""><figcaption></figcaption></figure>', '<VcBenefits />'),
    ],
    "help/comprehensive-overview-electronic-registries-and-verifiable-credentials/verifiable-credentials/use-cases": [
        # the use-cases slide (illustrations), rebuilt as a themed grid with the same eight use cases
        ('<figure><img src="/images/artboard-8-1-92d8c97b.png" alt=""><figcaption></figcaption></figure>', '<VcUseCases />'),
    ],
    "learn/readme/core-capabilities": [
        # an old slide (a wallet Sunbird RC no longer ships, no OID4VC, typos), replaced by a themed
        # component that lists the same capabilities and statuses as the capability matrix on the page
        ('<figure><img src="/images/core-3c5bce15.png" alt=""><figcaption></figcaption></figure>', '<CoreCapabilities />'),
        # the "7 verbs" wheel (an image, the only content of its section), rebuilt as a themed hub with the
        # same verbs and descriptions, so they can be read, searched and translated
        ('<figure><img src="/images/image-c529abba.png" alt=""><figcaption></figcaption></figure>', '<CoreVerbs />'),
    ],
    "learn/readme/workflows": [
        # the framework slide (an image), rebuilt as a themed component with the same steps, labels and arrows
        ('<figure><img src="/images/workflow-6b65f886.png" alt=""><figcaption></figcaption></figure>',
         '<WorkflowDiagram />'),
    ],
    "learn/readme/possibilities": [
        # the "Imagine Possibilities" slide, rebuilt as a themed component with the same registries and credentials
        ('<figure><img src="/images/possibilities-e4fd85e3.png" alt=""><figcaption></figcaption></figure>', '<PossibilitiesDiagram />'),
    ],
    "use/releases/registry": [
        # the old GitBook version this pointed to is gone (404); the release notes are on GitHub
        ('href="https://rc.sunbird.org/v0.0.14/use/releases"',
         'href="https://github.com/Sunbird-RC/sunbird-rc-core/releases/tag/v0.0.14"'),
    ],
    "engage/use-case-walkthroughs": [
        # link text named a domain Sunbird does not own; the link itself goes to the real sandbox
        ("[sandbox.rc.org](https://sandbox-rc.sunbird.org/presentation/)",
         "[sandbox-rc.sunbird.org/presentation](https://sandbox-rc.sunbird.org/presentation/)"),
    ],
}


def content_fixes(text, path):
    for wrong, right in CONTENT_FIXES.get(path, []):
        if wrong not in text:
            report["unhandled"].append(f"content fix no longer matches in {path}: {wrong[:50]}")
        text = text.replace(wrong, right)
    return text


LANGUAGES = {"English", "Português", "Português (Brasil)", "Español", "Français", "Hindi", "हिन्दी"}
DETAILS = r"<details(?: open)?>\s*<summary>([^<]+)</summary>\s*(.*?)\s*</details>"


def language_tabs(text):
    """GitBook pages show the same text in several languages as stacked <details> blocks.
    Turn each run of them into tabs; sharedStateKey keeps every group on the page on the same language."""
    def swap(m):
        blocks = re.findall(DETAILS, m.group(0), re.S)
        if len(blocks) < 2 or not all(lang.strip() in LANGUAGES for lang, _ in blocks):
            return m.group(0)
        tabs = "".join(f"== {lang.strip()}\n\n{body}\n\n" for lang, body in blocks)
        return f"::: tabs key:language\n{tabs}:::\n"
    return re.sub(r"(?:" + DETAILS + r"\s*){2,}", swap, text, flags=re.S)


def gif_to_video(text):
    """Animated GIF screen recordings are 10-25 MB each. Re-encode them as H.264 MP4 at CRF 18
    (visually identical, about 80-90% smaller) and play them like a GIF: autoplay, muted, looping."""
    def swap(m):
        tag, src = m.group(0), m.group(1)
        gif = IMG_DIR / src.rsplit("/", 1)[-1]
        mp4 = MEDIA_DIR / (gif.stem + ".mp4")
        if not mp4.exists():
            if not gif.exists():
                report["unhandled"].append(f"gif missing {gif.name}")
                return tag
            MEDIA_DIR.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(gif), "-movflags", "+faststart",
                            "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-an", str(mp4)], check=True)
            report["gifs_converted"] = report.get("gifs_converted", 0) + 1
        gif.unlink(missing_ok=True)  # the MP4 replaces it; the GIF is not kept in the repo
        alt = re.search(r'alt="([^"]*)"', tag)
        label = f' label="{alt.group(1)}"' if alt and alt.group(1) else ""
        return f'<DemoVideo src="/{MEDIA_DIR.name}/{mp4.name}"{label} />'
    return re.sub(r'<img src="(/images/[^"]+\.gif)"[^>]*>', swap, text)


MAGIC = {b"GIF8": "gif", b"\x89PNG": "png", b"\xff\xd8\xff": "jpg", b"RIFF": "webp"}


def fetch_drive(file_id):
    """Download a Google Drive-hosted image (lh3.googleusercontent.com/d/<id>) into the repo.
    The URL has no file name, so the type comes from the file's first bytes."""
    for ext in ("gif", "png", "jpg", "webp"):
        existing = IMG_DIR / f"gdrive-{file_id[:12].lower()}.{ext}"
        mp4 = MEDIA_DIR / f"gdrive-{file_id[:12].lower()}.mp4"
        if existing.exists() or (ext == "gif" and mp4.exists()):
            return f"/{IMG_DIR.name}/{existing.name}"
    url = f"https://lh3.googleusercontent.com/d/{file_id}"
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=180).read()
    except Exception as e:  # noqa
        report["unhandled"].append(f"download failed {url}: {e}")
        return url
    ext = next((e for magic, e in MAGIC.items() if data.startswith(magic)), "bin")
    dest = IMG_DIR / f"gdrive-{file_id[:12].lower()}.{ext}"
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    report["images"] += 1
    return f"/{IMG_DIR.name}/{dest.name}"


def localise_images(text):
    # images linked straight from Google Drive: bring them into the repo too
    text = re.sub(r'(src=")https://lh3\.googleusercontent\.com/d/([\w-]+)(")',
                  lambda m: m.group(1) + fetch_drive(m.group(2)) + m.group(3), text)
    # inside src="..." anything up to the closing quote; in Markdown allow one level of (...) in the URL
    text = re.sub(r'(src=")(' + GB + r'[^"]*)(")', lambda m: m.group(1) + fetch(m.group(2), IMG_DIR, "images") + m.group(3), text)
    text = re.sub(r"(!\[[^\]]*\]\()(" + GB + r"[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)(\))",
                  lambda m: m.group(1) + fetch(m.group(2), IMG_DIR, "images") + m.group(3), text)
    return text


# ---------------------------------------------------------------- GitBook block conversion
TAG = re.compile(r"\{%\s*(end)?([a-z-]+)((?:\s+[a-zA-Z-]+=\"[^\"]*\")*)\s*%\}")


def attrs(s):
    return {k: v for k, v in re.findall(r'([a-zA-Z-]+)="([^"]*)"', s)}


def parse(text):
    """Split into a tree of str and dict(name, attrs, children)."""
    root = {"name": "root", "attrs": {}, "children": []}
    stack, pos = [root], 0
    for m in TAG.finditer(text):
        stack[-1]["children"].append(text[pos:m.start()])
        pos = m.end()
        end, name, a = m.group(1), m.group(2), attrs(m.group(3))
        report["blocks"][name] = report["blocks"].get(name, 0) + (0 if end else 1)
        if name in ("embed", "openapi") and not end:
            node = {"name": name, "attrs": a, "children": []}
            stack[-1]["children"].append(node)
            # GitBook allows these without an end tag; only open a block if the end tag comes first
            close = re.search(r"\{%\s*end" + name + r"\s*%\}", text[m.end():])
            nxt = re.search(r"\{%\s*" + name + r"\s", text[m.end():])
            if close and (not nxt or close.start() < nxt.start()):
                stack.append(node)
            continue
        if end:
            if stack[-1]["name"] == name:
                stack.pop()
            else:
                report["unhandled"].append(f"unbalanced end{name}")
            continue
        node = {"name": name, "attrs": a, "children": []}
        stack[-1]["children"].append(node)
        if name in ("hint", "tabs", "tab", "stepper", "step", "columns", "column", "content-ref", "code", "updates", "update"):
            stack.append(node)
        else:
            report["unhandled"].append(f"unknown tag {name}")
    stack[-1]["children"].append(text[pos:])
    return root


def height(node):
    kids = [c for c in node["children"] if isinstance(c, dict)]
    return 1 + max((height(k) for k in kids), default=0)


HINT = {"info": "info", "warning": "warning", "danger": "danger", "success": "tip"}


def unwrap_url(u):
    return u.strip().strip("<>")


def render(node):
    out = []
    for c in node["children"]:
        out.append(c if isinstance(c, str) else render_block(c))
    return "".join(out)


def render_block(n):
    name, a = n["name"], n["attrs"]
    inner = render(n)
    fence = ":" * (2 + height(n))  # outer containers get more colons than nested ones
    if name in ("columns", "column"):
        fence += ":"  # room for the ::: tabs that language_tabs adds inside a column later
    if name == "hint":
        return f"\n{fence} {HINT.get(a.get('style'), 'info')}\n{inner.strip()}\n{fence}\n"
    if name == "tabs":
        return f"\n{fence} tabs\n{inner.strip()}\n{fence}\n"
    if name == "tab":
        return f"\n== {a.get('title', 'Tab').strip()}\n\n{inner.strip()}\n"
    if name == "stepper":
        return f"\n{fence} steps\n{inner.strip()}\n{fence}\n"
    if name == "step":
        return f"\n{fence} step\n{inner.strip()}\n{fence}\n"
    if name == "columns":
        return f"\n{fence} columns\n{inner.strip()}\n{fence}\n"
    if name == "column":
        return f"\n{fence} column\n{inner.strip()}\n{fence}\n"
    if name == "content-ref":
        return f"\n{fence} card\n{inner.strip()}\n{fence}\n"
    if name in ("updates",):
        return f"\n{inner.strip()}\n"
    if name == "update":
        tags = ", ".join(t.replace("-", " ") for t in a.get("tags", "").split(",") if t)
        meta = f'*{a.get("date", "")}{" · " + tags if tags else ""}*'
        body = inner.strip()
        # put the date line after the release heading
        body = re.sub(r"^(## .*\n)", lambda m: m.group(1) + "\n" + meta + "\n", body, count=1) if body.startswith("## ") else meta + "\n\n" + body
        return f"\n{body}\n\n---\n"
    if name == "code":
        body = inner.strip()
        title = a.get("title")
        ln = a.get("lineNumbers") == "true"

        def addinfo(m):
            info = m.group(1)
            if title:
                info += f" [{title}]"
            if ln:
                info += " :line-numbers"
            return "```" + info + "\n"
        return "\n" + re.sub(r"^```([^\n]*)\n", addinfo, body, count=1) + "\n"
    if name == "embed":
        url = unwrap_url(a.get("url", ""))
        caption = inner.strip()
        yt = re.search(r"(?:youtube\.com/watch\?(?:.*&)?v=|youtu\.be/)([\w-]{11})", url)
        if yt:
            embed = f'<YouTube id="{yt.group(1)}" title="{caption or "Video"}" />'
        elif re.search(r"\.(mp4|webm|mov)(\?|$)", url):
            embed = f'<DemoVideo src="{fetch(url, MEDIA_DIR, "media")}" controls />'
        else:
            embed = f"[{caption or url}]({url})"
        if caption and not yt:
            caption = ""
        return f"\n{embed}\n" + (f"\n*{caption}*\n" if caption else "")
    if name == "openapi":
        src = unwrap_url(a.get("src", ""))
        spec = src.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        return f'\n<ApiOperation spec="{spec}" path="{a.get("path")}" method="{a.get("method")}" />\n'
    report["unhandled"].append(f"render {name}")
    return inner


# ---------------------------------------------------------------- HTML to Markdown
# GitBook's export mixes HTML into the Markdown: tables, figures, links, bold and code, coloured text and
# expandable sections. Pages here are plain Markdown, so everything that has a Markdown form is converted.
# What Markdown cannot express (a video, a YouTube player, the redrawn diagrams) is a component, not HTML.
CODE_TOKEN = "\x02{}\x03"


def code_span(text):
    text = html.unescape(text)
    fence = "``" if "`" in text else "`"
    pad = " " if fence == "``" else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def md_inline(s, in_table=False):
    """Inline HTML -> Markdown. Code spans are set aside first so their text is never touched."""
    codes = []

    def keep(text):
        codes.append(text)
        return CODE_TOKEN.format(len(codes) - 1)

    s = re.sub(r"`+[^`\n]*?`+", lambda m: keep(m.group(0)), s)
    s = re.sub(r"<code>(.*?)</code>", lambda m: keep(code_span(m.group(1))), s, flags=re.S)
    previous = None
    while previous != s:  # innermost tags first, until nothing changes
        previous = s
        s = re.sub(r"<mark\b[^>]*>(.*?)</mark>", r"\1", s, flags=re.S)  # GitBook text colour: keep the text
        s = re.sub(r"<span\b[^>]*>([^<]*?)</span>", r"\1", s)
        s = re.sub(r"<(strong|b)>([^<]*?)</\1>", lambda m: f"**{m.group(2).strip()}**" if m.group(2).strip() else "", s)
        s = re.sub(r"<(em|i)>([^<]*?)</\1>", lambda m: f"*{m.group(2).strip()}*" if m.group(2).strip() else "", s)
        s = re.sub(r"\s*<a\b[^>]*>\s*</a>", "", s)  # empty anchors (GitBook's heading ids; nothing links to them)
        s = re.sub(r'<a href="([^"]*)"[^>]*>([^<]*?)</a>', lambda m: f"[{m.group(2).strip() or m.group(1)}]({m.group(1)})", s)
        s = re.sub(r"<img ([^>]*?)/?>", lambda m: image(m.group(1)), s)
    s = re.sub(r"</?p>", " " if in_table else "\n\n", s)
    s = re.sub(r"<br\s*/?>", " " if in_table else "\\\\\n", s)
    return re.sub(r"\x02(\d+)\x03", lambda m: codes[int(m.group(1))], s)


def image(attrs):
    src = re.search(r'src="([^"]*)"', attrs)
    alt = re.search(r'alt="([^"]*)"', attrs)
    return f"![{alt.group(1) if alt else ''}]({src.group(1) if src else ''})"


def md_table(table):
    """A GitBook HTML table (one row per <tr>, no nested tables) as a GFM table. A cell keeps its text, links,
    bold, code and images; its paragraphs run together, since a Markdown table cell is one line."""
    rows = []
    for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", table, re.S):
        cells = []
        for _, cell in re.findall(r"<(t[hd])\b[^>]*>(.*?)</\1>", tr, re.S):
            text = " ".join(md_inline(cell, in_table=True).split())
            cells.append(re.sub(r"(?<!\\)\|", r"\\|", text))
        rows.append(cells)
    if not rows:
        return table
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    line = lambda r: "| " + " | ".join(r) + " |"
    return "\n".join([line(rows[0]), line(["---"] * width)] + [line(r) for r in rows[1:]])


def md_details(text):
    """<details><summary>Title</summary> body </details> -> a heading one level below the section it is in."""
    def swap(m):
        before = text[:m.start()]
        levels = re.findall(r"^(#{1,6}) ", before, re.M)
        level = min(len(levels[-1]) + 1 if levels else 3, 6)
        title = " ".join(re.sub(r"<[^>]+>|\*\*", "", m.group(1)).split())
        # \x04 marks the new heading until all are done, so the next section is not placed under this one
        return f"\n\x04{'#' * level} {title}\n\n{m.group(2).strip()}\n"
    previous = None
    while previous != text:  # one at a time: a section's level comes from the page's own heading before it
        previous = text
        text = re.sub(r"<details(?: open)?>\s*<summary>(.*?)</summary>(.*?)</details>", swap, text, count=1, flags=re.S)
    return text.replace("\x04", "")


def v_pre(body):
    """Vue reads {{ }} as template code, also in inline code. Wrap each paragraph, list or table that has one
    in VitePress's ::: v-pre container, which shows it as written. (Fenced code blocks need nothing.)"""
    parts = re.split(r"(^[ \t]*```.*?^[ \t]*```[^\n]*$)", body, flags=re.S | re.M)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"(?:^[^\n]+\n?)+", lambda m: f"::: v-pre\n{m.group(0).rstrip()}\n:::\n" if "{{" in m.group(0)
                          and not m.group(0).lstrip().startswith(":::") else m.group(0), parts[i], flags=re.M)
    return "".join(parts)


def required_column(body):
    """GitBook marks a required parameter with an asterisk after its name (name\\*). In a table whose first
    column has such names, say it in words instead: a Required column (Yes or No) after the Type column
    (or after the name), and the name without the asterisk."""
    def cells(row):
        return [c.strip() for c in re.split(r"(?<!\\)\|", row.strip())[1:-1]]

    def table(m):
        rows = [cells(r) for r in m.group(0).rstrip("\n").split("\n")]
        head, body_rows = rows[0], rows[2:]
        if len(rows) < 3 or not any(r and r[0].endswith("\\*") for r in body_rows):
            return m.group(0)
        at = next((i + 1 for i, h in enumerate(head) if h.strip("* ").lower() == "type"), 1)
        out = [head[:at] + ["Required"] + head[at:], ["---"] * (len(head) + 1)]
        for r in body_rows:
            req = bool(r) and r[0].endswith("\\*")
            if req:
                r = [r[0][:-2].rstrip()] + r[1:]
            out.append(r[:at] + ["Yes" if req else "No"] + r[at:])
        return "\n".join("| " + " | ".join(r) + " |" for r in out) + "\n"

    parts = re.split(r"(^[ \t]*```.*?^[ \t]*```[^\n]*$)", body, flags=re.S | re.M)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"(?:^\|.*\|[ \t]*\n?)+", table, parts[i], flags=re.M)
    return "".join(parts)


def html_to_markdown(body):
    body = md_details(body)  # first: an expandable section can hold a code block
    parts = re.split(r"(^[ \t]*```.*?^[ \t]*```[^\n]*$)", body, flags=re.S | re.M)
    for i in range(0, len(parts), 2):
        t = parts[i]
        t = re.sub(r"<table\b.*?</table>", lambda m: "\n\n" + md_table(m.group(0)) + "\n\n", t, flags=re.S)
        t = re.sub(r'<div data-with-frame="true">(.*?)</div>', r"\1", t, flags=re.S)

        def figure(m):
            inner = m.group(1)
            cap = re.search(r"<figcaption>(.*?)</figcaption>", inner, re.S)
            caption = " ".join(md_inline(cap.group(1), in_table=True).split()) if cap else ""
            inner = re.sub(r"<figcaption>.*?</figcaption>", "", inner, flags=re.S)
            return "\n\n" + md_inline(inner).strip() + (f"\n\n*{caption}*" if caption else "") + "\n\n"
        t = re.sub(r"<figure>(.*?)</figure>", figure, t, flags=re.S)
        t = md_inline(t)
        parts[i] = t
    body = re.sub(r"\n{3,}", "\n\n", "".join(parts))
    # Anything left over is reported, so it can be handled here rather than slip through
    text = re.sub(r"`[^`\n]*`", "", re.sub(r"^[ \t]*```.*?^[ \t]*```", "", body, flags=re.S | re.M))
    text = re.sub(r"<[\w.+-]+@[\w.-]+>", "", text)  # email autolinks are Markdown
    for tag in sorted(set(re.findall(r"(?<!\\)<([a-z][a-z0-9]*)\b", text))):
        report["unhandled"].append(f"HTML left in page: <{tag}>")
    return body


# ---------------------------------------------------------------- text fixes outside code
def outside_code(text, fn):
    parts = re.split(r"(^```.*?^```[^\n]*$)", text, flags=re.S | re.M)
    for i in range(0, len(parts), 2):
        segs = re.split(r"(`[^`\n]+`)", parts[i])
        for j in range(0, len(segs), 2):
            segs[j] = fn(segs[j])
        parts[i] = "".join(segs)
    return "".join(parts)


# Pages given cleaner URLs than GitBook's (GitBook nests a section's pages under its README).
# The old URLs keep working through small redirect pages in public/.
PATH_MOVES = {
    "learn/readme": "learn/overview",
    "learn/readme/why-do-we-need-sunbird-rc": "learn/why-do-we-need-sunbird-rc",
    "learn/readme/what-sunbird-rc-is-and-what-its-not": "learn/what-you-get-and-what-you-build",
    "learn/readme/core-capabilities": "learn/core-capabilities",
    "learn/readme/workflows": "learn/workflows",
    "learn/readme/possibilities": "learn/possibilities",
    "use/getting-started/developer-setup": "use/developer-setup",
    "use/getting-started/installation": "use/installation",
    "use/getting-started/installation/registry-cli": "registry/install/registry-cli",
    "use/getting-started/installation/docker-compose-setup": "registry/install/docker-compose",
    "use/getting-started/installation/helm-setup": "registry/install/helm",
    "use/getting-started/installation/credentialling-services-setup-dev-docker-helm": "credentials/install/services-setup",
    "use/getting-started/for-existing-adopters": "use/for-existing-adopters",
    "engage/use-case-walkthroughs": "learn/use-case-walkthroughs",
    "engage/discussions": "community/discussions",
    "engage/contributing": "community/contributing",
    "engage/contribution-guidebook": "community/contribution-guidebook",
    "engage/code-of-conduct": "community/code-of-conduct",
    "use/developer-guide/schema-setup": "registry/schemas",
    "use/developer-guide/environment-variable-reference": "registry/configure/environment-variables",
    "use/developer-guide/configuration-reference": "registry/configure/configuration-files",
    "use/developer-guide/metrics": "registry/configure/metrics",
    "use/developer-guide/backup-and-restore": "registry/configure/backup-and-restore",
    "use/developer-guide/generic-iam": "registry/identity/identity-providers",
    "use/developer-guide/custom-keycloak-build": "registry/identity/custom-keycloak-build",
    "use/integrations/sso-with-existing-systems": "registry/identity/sso-with-existing-systems",
    "use/integrations/digilocker-meripehchaan-sso": "registry/identity/digilocker-meripehchaan-sso",
    "use/developer-guide/working-with-source-code": "registry/develop/source-code",
    "use/developer-guide/setup-backend": "registry/develop/backend",
    "use/developer-guide/setup-frontend": "registry/develop/frontend",
    "use/releases/registry": "registry/releases",
    "use/integrations/wallet-integration": "credentials/wallets/wallet-integration",
    "use/connectors/openid-for-verifiable-credentials-oid4vci": "credentials/wallets/openid4vci",
    "use/developer-guide/vc-verification-module": "credentials/wallets/vc-verification-module",
    "use/integrations/digilocker-integration": "credentials/wallets/digilocker",
    "use/releases/credentialing": "credentials/releases",
}


# Whole folders given shorter URLs: every page under the old prefix moves under the new one
PREFIX_MOVES = {
    "help/comprehensive-overview-electronic-registries-and-verifiable-credentials/": "help/",
    "use/developer-guide/schema-setup/": "registry/schemas/",
    "use/developer-guide/backup-and-restore/": "registry/configure/backup-and-restore/",
    "use/releases/registry/": "registry/releases/",
    "use/releases/credentialing/": "credentials/releases/",
    "registry/technical-overview/": "registry/architecture/",
    "credentials/technical-overview/": "credentials/architecture/",
}
# Link-only landing pages dropped entirely; their URLs redirect to the given page
DROPPED = {
    "help/comprehensive-overview-electronic-registries-and-verifiable-credentials": "help/verifiable-credentials",
    # Schema Setup only listed the four schema pages, all with broken links; the sidebar group does that job
    "use/developer-guide/schema-setup": "registry/schemas/introduction-to-schemas",
}


# Links that are already broken (404) on the live GitBook site, pointing at pre-restructure paths.
LINK_FIXES = {
    "learn/technical-overview/registry/high-level-architecture": "registry/technical-overview/high-level-architecture",
    "learn/technical-overview/credentialling/high-level-architecture": "credentials/technical-overview/high-level-architecture",
    "api-reference/registry-apis/schema/create-schema": "registry/api-reference/schema/create-schema",
    "api-reference/registry-apis/registry/invite-an-entity": "registry/api-reference/registry/invite-an-entity",
    "api-reference/registry-apis/registry/get-an-entity": "registry/api-reference/registry/get-an-entity",
    "use/developers-guide/functional-registry/schema-setup/schema-configuration": "use/developer-guide/schema-setup/schema-configuration",
    "api-reference/registry-apis": "registry/",
}


def fix_links(t):
    def site_link(m):
        path, frag = m.group(1), m.group(2) or ""
        path = re.sub(r"\.md$", "", path)
        path = LINK_FIXES.get(path, path)
        path = PATH_MOVES.get(path, path)
        return "/" + path + frag
    # (a URL ends at a space, quote, bracket or parenthesis, so [url](url) is read as two URLs)
    t = re.sub(r"https://rc\.sunbird\.org/([^\s()\[\]\"'#>]*?)(?:\.md)?(#[^\s()\[\]\"'>]*)?(?=[\s()\[\]\"'>])", site_link, t)
    return t


# GitBook text colours (named, or GitBook tokens like $info) -> VitePress theme colours that adapt to dark mode
MARK_COLOURS = {
    "red": "var(--vp-c-red-1)", "green": "var(--vp-c-green-1)", "blue": "var(--vp-c-indigo-1)",
    "orange": "var(--vp-c-brand-1)", "yellow": "var(--vp-c-yellow-1)", "purple": "var(--vp-c-purple-1)",
    "$primary": "var(--vp-c-brand-1)", "$info": "var(--vp-c-indigo-1)", "$success": "var(--vp-c-green-1)",
    "$warning": "var(--vp-c-yellow-1)", "$danger": "var(--vp-c-red-1)",
}


def fix_mark_colours(t):
    return re.sub(r'(<mark style="color:)([$\w]+)(;?")',
                  lambda m: m.group(1) + MARK_COLOURS.get(m.group(2), m.group(2)) + m.group(3), t)


def autolinks(text):
    """GitBook autolinks <https://x>. On a line of raw HTML (a table, say) they become <a> tags, since Markdown
    is not read there. Elsewhere they become Markdown links: markdown-it would link the URL text of an <a> tag a
    second time, nesting a link inside the link."""
    def link(url, html_line):
        if "{" in url:
            # A URL with a placeholder, such as http://localhost:{port}, is not an address anyone can open:
            # show it as code, like the {registry-url} placeholders beside it
            return f"<code>{url}</code>" if html_line else f"`{url}`"
        if html_line:
            return f'<a href="{url}">{url}</a>'
        return f"[{url}]({url})"

    parts = re.split(r"(^```.*?^```[^\n]*$)", text, flags=re.S | re.M)
    for i in range(0, len(parts), 2):
        lines = parts[i].split("\n")
        for n, line in enumerate(lines):
            # raw HTML only when the line starts with a block-level tag; a line starting <a> is still Markdown
            html_line = re.match(r"\s*</?(?:table|thead|tbody|tr|td|th|div|p|details|summary|figure|figcaption|ul|ol|li"
                                 r"|blockquote|pre|h[1-6])\b", line)
            segs = re.split(r"(`[^`\n]+`)", line)
            for j in range(0, len(segs), 2):
                segs[j] = re.sub(r"<(https?://[^>\s]+)>", lambda m: link(m.group(1), html_line), segs[j])
            lines[n] = "".join(segs)
        parts[i] = "\n".join(lines)
    return "".join(parts)


def text_fixes(t):
    t = fix_mark_colours(t)
    return t


PAGE_COVERS = {}  # page path -> component to place above the title (GitBook covers are not exported)

CLIENT_TOOLS = {"curl", "httpie", "wget", "postman", "python", "javascript", "node.js", "java", "go"}
RUN = re.compile(r"(?:^#{2,6} [^\n]+\n\n```[^\n]*\n(?:.*?\n)?```\n\n?){2,}", re.M | re.S)
PAIR = re.compile(r"^#{2,6} ([^\n]+)\n\n```([^\n]*)\n(.*?\n)?```", re.M | re.S)


def code_groups(text):
    """Turn runs like '#### cURL' + code, '#### HTTPie' + code into one VitePress code group."""
    def group(m):
        pairs = PAIR.findall(m.group(0))
        if not all(h.strip().lower() in CLIENT_TOOLS for h, _, _ in pairs):
            return m.group(0)  # numbered walkthrough steps etc. stay as they are
        blocks = "".join(f"```{(lang.strip() or 'shell')} [{h.strip()}]\n{code}```\n" for h, lang, code in pairs)
        return f"::: code-group\n{blocks}:::\n\n"
    return RUN.sub(group, text)


def convert(raw, page):
    body = raw.split("\n---\n\n# Agent Instructions")[0]
    lines = body.splitlines()
    if lines and lines[0].startswith("> For the complete documentation index"):
        lines = lines[1:]
    body = "\n".join(lines).strip() + "\n"
    # GitBook's export sometimes puts a closing tag inside the last table row: "| {% endtab %} |   |"
    body = re.sub(r"^\|\s*(\{%\s*end[a-z-]+\s*%\})\s*\|[\s|]*$", r"\n\1", body, flags=re.M)
    body = render(parse(body))
    body = code_groups(body)
    body = localise_images(body)
    body = gif_to_video(body)
    body = language_tabs(body)
    body = content_fixes(body, page.get("live_path", page["path"]))  # keyed by the GitBook path
    body = autolinks(body)
    body = outside_code(body, text_fixes)
    body = fix_links(body)
    body = html_to_markdown(body)
    body = required_column(body)
    body = v_pre(body)
    body = re.sub(r"\n{3,}", "\n\n", body)
    # GitBook page covers are not in the Markdown export; add the ones we rebuilt as components
    if page["path"] in PAGE_COVERS:
        body = PAGE_COVERS[page["path"]] + "\n\n" + body
    fm = {"title": TITLE_OVERRIDES.get(page.get("live_path", page["path"]), page["title"])}
    if page["desc"]:
        fm["description"] = page["desc"]
    head = "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in fm.items()) + "---\n\n"
    return head + body


# ---------------------------------------------------------------- moved pages
for p in pages:
    for old_prefix, new_prefix in PREFIX_MOVES.items():
        if p["path"].startswith(old_prefix):
            PATH_MOVES[p["path"]] = new_prefix + p["path"][len(old_prefix):]
PATH_MOVES.update(DROPPED)  # links to a dropped page go to its replacement
for p in [p for p in pages if p["path"] in DROPPED]:
    (OUT / (p["path"] + ".md")).unlink(missing_ok=True)
pages = [p for p in pages if p["path"] not in DROPPED]
for p in pages:
    p["live_path"] = p["path"]
    if p["path"] in PATH_MOVES:
        p["path"] = PATH_MOVES[p["path"]]
for old_path in PATH_MOVES:
    (OUT / (old_path + ".md")).unlink(missing_ok=True)  # copies from earlier runs
# Old URL -> new URL. The site build (buildEnd in .vitepress/config.mts) turns these into redirect pages,
# prefixed with the site's base path, so they work on rc.sunbird.org and under a sub-path alike.
REDIRECTS = dict(PATH_MOVES)
REDIRECTS.update({old: "" for old in MERGED_INTO_HOME})  # merged into the home page
REDIRECTS["registry/schemas"] = DROPPED["use/developer-guide/schema-setup"]  # this site's URL for the dropped page
# Linked from the sunbird-rc-core issue templates ("Installation and getting started"); not a GitBook page
REDIRECTS["use/getting-started/install-sunbird-rc"] = "use/getting-started"
(OUT / ".vitepress").mkdir(exist_ok=True)
(OUT / ".vitepress" / "redirects.json").write_text(json.dumps(dict(sorted(REDIRECTS.items())), indent=2) + "\n")

# ---------------------------------------------------------------- write pages
for p in pages:
    raw = (LIVE / "raw" / (p["live_path"] + ".md")).read_text()
    dest = OUT / (p["path"] + ".md")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(convert(raw, p))

# Remove Markdown left behind by earlier runs (pages that have since moved or been dropped)
CONTENT_DIRS = ["learn", "use", "community", "help", "registry", "credentials", "engage"]
keep = {p["path"] + ".md" for p in pages} | {"registry/index.md", "credentials/index.md"}
for d in CONTENT_DIRS:
    for f in sorted((OUT / d).rglob("*.md")) if (OUT / d).exists() else []:
        rel = f.relative_to(OUT).as_posix()
        if rel not in keep:
            f.unlink()
            report.setdefault("removed_stale", []).append(rel)
    for sub in sorted((OUT / d).rglob("*"), reverse=True) if (OUT / d).exists() else []:
        if sub.is_dir() and not any(sub.iterdir()):
            sub.rmdir()

# openapi specs (vendored copy of sunbird-rc-core/api-documentation)
(OUT / "openapi").mkdir(exist_ok=True)
for f in (LIVE / "openapi").glob("*.yaml"):
    shutil.copy(f, OUT / "openapi" / f.name)

# public/logo.png is a hand-cropped asset kept in the repo; this script does not touch it.


# ---------------------------------------------------------------- sidebar
GROUP_TITLES = {"learn": "Learn", "use": "Use", "engage": "Engage", "help": "Help",
                "technical-overview": "Technical Overview", "api-reference": "API Reference"}


def build(items, prefix_depth):
    groups, order = {}, []
    for p in items:
        seg = p["path"].split("/")[prefix_depth]
        if seg not in groups:
            groups[seg] = []
            order.append(seg)
        groups[seg].append(p)
    result = []
    for seg in order:
        nodes, by_path = [], {}
        for p in groups[seg]:
            node = {"text": p["title"], "link": "/" + p["path"]}
            by_path[p["path"]] = node
            parent = p["path"].rsplit("/", 1)[0]
            while parent and parent not in by_path:
                parent = parent.rsplit("/", 1)[0] if "/" in parent else ""
            if parent:
                by_path[parent].setdefault("items", []).append(node)
                by_path[parent]["collapsed"] = True
            else:
                nodes.append(node)
        result.append({"text": GROUP_TITLES.get(seg, seg.replace("-", " ").title()), "items": nodes})
    return result


kb = [p for p in pages if p["space"] == "RC Knowledge Base"]
reg = [p for p in pages if p["space"] == "Registry"]
cred = [p for p in pages if p["space"] == "Credentials"]


def section(title, items):
    """A collapsible top-level sidebar section; VitePress opens it when the current page is inside."""
    groups = [dict(g, collapsed=True) for g in build(items, 1)]
    return {"text": title, "collapsed": True, "items": groups}


# One sidebar for the whole site, organised by what the reader is doing. Registry and Credentials can be
# adopted on their own, so each is a self-contained section. Only the sidebar is arranged this way:
# every page keeps its live GitBook URL. Labels here override page titles in the sidebar only.
#   (path, label)                         a page
#   (path, label, [children])             a page with sub-pages
#   ("group", label, [children])          a heading without a page
#   ("api", label, space, segment)        an API reference tree, built from the live page order
SIDEBAR = [
    ("group", "Learn", [
        ("learn/overview", "Overview"),
        ("learn/why-do-we-need-sunbird-rc", "Why Sunbird RC"),
        ("learn/what-you-get-and-what-you-build", "What you get and what you build"),
        ("learn/core-capabilities", "Core capabilities"),
        ("learn/workflows", "How it works"),
        ("learn/possibilities", "Possibilities"),
        ("learn/use-case-walkthroughs", "Use case Walkthroughs"),
        ("learn/adopters", "Adopters"),
    ]),
    ("group", "Use", [
        ("use/getting-started", "Choose your path"),
        ("use/developer-setup", "Prerequisites"),
        ("use/installation", "Installation options"),
        ("use/releases", "What's new"),
        ("use/for-existing-adopters", "Upgrading"),
    ]),
    ("group", "Registry", [
        ("group", "Architecture", [
            ("registry/architecture/high-level-architecture", "Architecture"),
            ("registry/architecture/technical-specification-draft", "Technical specification (draft)"),
            ("registry/architecture/infrastructure-requirements", "Requirements"),
        ]),
        ("group", "Install", [
            ("registry/install/registry-cli", "Registry CLI"),
            ("registry/install/docker-compose", "Docker Compose"),
            ("registry/install/helm", "Helm (Kubernetes)"),
        ]),
        ("group", "Schemas", [
            ("registry/schemas/introduction-to-schemas", "Introduction"),
            ("registry/schemas/creating-your-own-schemas", "Create your own"),
            ("registry/schemas/schema-configuration", "Configuration"),
            ("registry/schemas/create-schemas-with-custom-password", "Custom passwords"),
        ]),
        ("group", "Configure and operate", [
            ("registry/configure/environment-variables", "Environment variables"),
            ("registry/configure/configuration-files", "Configuration files"),
            ("registry/configure/metrics", "Metrics and events"),
            ("registry/configure/backup-and-restore", "Backup and restore", [
                ("registry/configure/backup-and-restore/postgresql", "PostgreSQL"),
                ("registry/configure/backup-and-restore/cassandra", "Cassandra"),
            ]),
        ]),
        ("group", "Identity and access", [
            ("registry/identity/identity-providers", "Identity providers (IAM)"),
            ("registry/identity/custom-keycloak-build", "Custom Keycloak build"),
            ("registry/identity/sso-with-existing-systems", "SSO with existing systems"),
            ("registry/identity/digilocker-meripehchaan-sso", "DigiLocker MeriPehchaan SSO"),
        ]),
        ("group", "Develop", [
            ("registry/develop/source-code", "Work with the source code"),
            ("registry/develop/backend", "Set up the backend"),
            ("registry/develop/frontend", "Set up the frontend"),
        ]),
        ("api", "API reference", "Registry", "api-reference"),
        ("registry/releases", "Releases", [
            ("registry/releases/v2.1.0", "v2.1.0 (latest)"),
            ("registry/releases/v2.0.3", "v2.0.3"),
            ("registry/releases/v1.0.0", "v1.0.0"),
        ]),
    ]),
    ("group", "Credentials", [
        ("group", "Architecture", [
            ("credentials/architecture/high-level-architecture", "Architecture"),
            ("credentials/architecture/technical-specification-draft", "Technical specification (draft)"),
            ("credentials/architecture/tech-stack-and-requirements", "Requirements"),
        ]),
        ("group", "Install", [
            ("credentials/install/services-setup", "Dev, Docker Compose and Helm"),
        ]),
        ("group", "Wallets and verification", [
            ("credentials/wallets/wallet-integration", "Wallet integration (OpenID4VC)"),
            ("credentials/wallets/openid4vci", "OpenID4VCI connector"),
            ("credentials/wallets/vc-verification-module", "VC verification module"),
            ("credentials/wallets/digilocker", "DigiLocker wallet"),
        ]),
        ("api", "API reference", "Credentials", "api-reference"),
        ("credentials/releases", "Releases", [
            ("credentials/releases/v2.1.0-latest-release", "v2.1.0 (latest)"),
            ("credentials/releases/v2.0.3", "v2.0.3"),
            ("credentials/releases/v2.0.0", "v2.0.0"),
        ]),
    ]),
    ("group", "Reference", [
        ("help/faqs", "FAQs"),
        ("help/terminology", "Glossary"),
        ("tree", "help/verifiable-credentials", "Verifiable credentials"),
        ("tree", "help/electronic-registries", "Electronic registries"),
        ("help/leveraging-existing-data-stores-directories", "Leveraging existing data stores"),
        ("help/external-open-source-software-attributions", "Open source attributions"),
    ]),
    ("group", "Community", [
        ("community/discussions", "Discussion forum"),
        ("community/contributing", "Contributing"),
        ("community/contribution-guidebook", "Contribution guidebook"),
        ("help/roadmap", "Roadmap"),
        ("community/code-of-conduct", "Code of Conduct"),
    ]),
]
# Landing pages that only link to their sub-pages; still published, but the sidebar lists the sub-pages instead
UNLISTED = {"use/developer-guide", "use/integrations", "use/connectors"}
# Sections shown open; the rest start collapsed and open when the current page is inside them
OPEN = {"Learn", "Use", "Registry", "Credentials", "Community", "Reference"}

API_GROUPS = {"Schema": "Schema APIs", "Registry": "Entity APIs", "Attestation API": "Attestation APIs",
              "Claims API": "Claims APIs", "Discovery API": "Discovery APIs", "File storage API": "File storage APIs"}
ACRONYMS = {"id": "ID", "api": "API", "apis": "APIs", "json": "JSON", "vc": "VC", "oid4vc": "OID4VC", "qr": "QR",
            "did": "DID", "sso": "SSO", "iam": "IAM"}


def sentence_case(title):
    words = title.replace("/ ", "or ").split()
    out = []
    for i, w in enumerate(words):
        low = w.lower()
        if low in ACRONYMS:
            out.append(ACRONYMS[low])
        elif i == 0:
            out.append(w[:1].upper() + w[1:])
        elif w.isupper() or any(c.isdigit() for c in w):
            out.append(w)
        else:
            out.append(low)
    return " ".join(out)


by_path = {p["path"]: p for p in pages}
placed = set()


def api_tree(space, segment):
    items = [p for p in pages if p["space"] == space and p["path"].split("/")[1] == segment]
    tree = build(items, 1)[0]["items"]

    def relabel(nodes):
        for n in nodes:
            placed.add(n["link"].lstrip("/"))
            n["text"] = sentence_case(n["text"])
            if "items" in n:
                relabel(n["items"])
    relabel(tree)
    for n in tree:  # group names that say what each set of APIs is for
        n["text"] = API_GROUPS.get(n["text"], n["text"])
    return tree


def subtree(path, label):
    """A page with every page below it, nested by URL, labels in sentence case."""
    node = {"text": label, "link": "/" + path, "collapsed": True, "items": []}
    placed.add(path)
    index = {path: node}
    for p in pages:
        if p["path"].startswith(path + "/"):
            child = {"text": sentence_case(p["title"]), "link": "/" + p["path"]}
            placed.add(p["path"])
            index[p["path"]] = child
            index[p["path"].rsplit("/", 1)[0]].setdefault("items", []).append(child)
    return node


def render_sidebar(entries, depth=0):
    out = []
    for e in entries:
        if e[0] == "group":
            node = {"text": e[1], "items": render_sidebar(e[2], depth + 1)}
            if depth > 0 or e[1] not in OPEN:
                node["collapsed"] = True
        elif e[0] == "api":
            node = {"text": e[1], "collapsed": True, "items": api_tree(e[2], e[3])}
        elif e[0] == "tree":
            node = subtree(e[1], e[2])
        else:
            path, label = e[0], e[1]
            if path not in by_path:
                report["unhandled"].append(f"sidebar lists a page that does not exist: {path}")
                continue
            placed.add(path)
            node = {"text": label, "link": "/" + path}
            if len(e) > 2:
                node["items"] = render_sidebar(e[2], depth + 1)
                node["collapsed"] = True
        out.append(node)
    return out


# Order: Learn, Use, Registry, Credentials, Community, Reference (as listed in SIDEBAR)
sidebar = render_sidebar(SIDEBAR)
# Any page the plan does not mention (for example, one added on GitBook later) goes in a visible group
unsorted = [p for p in pages if p["path"] not in placed and p["path"] not in UNLISTED]
if unsorted:
    sidebar.append({"text": "Not yet sorted", "items": [{"text": p["title"], "link": "/" + p["path"]} for p in unsorted]})
    report["unhandled"].append("pages missing from the sidebar plan: " + ", ".join(p["path"] for p in unsorted))
(OUT / ".vitepress").mkdir(exist_ok=True)
(OUT / ".vitepress" / "sidebar.json").write_text(json.dumps(sidebar, indent=2, ensure_ascii=False) + "\n")

# section landing pages keep the live /registry and /credentials URLs working
for sec, items in (("registry", reg), ("credentials", cred)):
    first = items[0]["path"].split("/", 1)[1]
    (OUT / sec / "index.md").write_text(f"<!--@include: ./{first}.md-->\n")

# Remove images and videos nothing references any more: GitBook images that a CONTENT_FIXES redraw replaced
# (they are downloaded before the fix swaps them out) and files left behind by earlier runs
SOURCES = [f for f in OUT.rglob("*") if f.suffix in {".md", ".vue", ".ts", ".mts", ".css", ".json"}
           and f.is_file() and not {"node_modules", "public", "dist", "cache"} & set(f.parts)]
referenced = "\n".join(f.read_text(errors="ignore") for f in SOURCES)
for d in (IMG_DIR, MEDIA_DIR):
    for f in sorted(d.iterdir()) if d.exists() else []:
        if f.is_file() and f"/{d.name}/{f.name}" not in referenced:
            f.unlink()
            report.setdefault("removed_unused_assets", []).append(f"{d.name}/{f.name}")

print(json.dumps(report, indent=1))

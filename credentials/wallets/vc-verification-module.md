---
title: "VC Verification Module"
description: "Legacy Angular library for scanning and verifying credential QR codes. Not part of the current Credentials release."
---

# VC Verification Module

An Angular library that scans a credential's QR code and verifies it, for Sunbird RC frontends.

[View the source on GitHub](https://github.com/Sunbird-RC/vc-verification)

::: warning Legacy: not part of the current Credentials release
* **Code:** its own repository, [`Sunbird-RC/vc-verification`](https://github.com/Sunbird-RC/vc-verification), published on npm as `vc-verification`. It is not in `sunbird-rc-core` and is not versioned with Sunbird RC releases.
* **Last release:** `0.0.15`, October 2023, built for Angular 16 (`@angular/core` 16.2.8, `@zxing/ngx-scanner` ^16.1.0). It hasn't changed since.
* **Built for the Registry, not for Credentials.** It unzips a `certificate.json` from the QR code and posts `{"signedCredentials": ...}` to `<baseUrl>/verify`, expecting `{verified, results}`: the shape of the Registry's [Verify API](/credentials/api-reference/other-apis/verify-api). Credentials v2 QR codes are encoded with MOSIP PixelPass, and `POST /credentials/verify` takes `{"verifiableCredential": ...}`, so the library can't verify credentials issued by the Credentials services.

To verify a credential with Credentials {{version:credentials}}, call `POST /credentials/verify` on the Credential Issuance service (see the [Credential Issuance APIs](/credentials/api-reference/credential-issuance-apis)), or request a presentation over [OpenID4VP](/credentials/wallets/wallet-integration).
:::

::::: steps
::: step
### Install the library

```bash
npm i vc-verification
```
:::

::: step
### Install the scanner

Install `@zxing/ngx-scanner` separately, matching your Angular version. `vc-verification` 0.0.15 expects Angular 16 and `@zxing/ngx-scanner` 16:

```bash
npm i @zxing/ngx-scanner@16
```

For older Angular versions (with older `vc-verification` releases):

| Angular Version                   | ngx-scanner version |
| --------------------------------- | ------------------- |
| 9.0.0 – <10                       | 3.0.0, 3.0.1        |
| 10.1.5                            | 3.1.0 – 3.1.3       |
| 11.2.11 \|\| ^12.0.4              | 3.2.0, 3.3.0        |
| 11.2.11 \|\| ^12.0.4 \|\| ^13.0.0 | 3.4.2, 3.5.0        |
| 16.x                              | 16.x                |

For anything beyond this table, check compatibility directly against the [`ngx-scanner` README](https://github.com/zxing-js/ngx-scanner#readme).
:::

:::: step
### Add the zbar-wasm script

```html [index.html]
<script src="https://cdn.jsdelivr.net/npm/@undecaf/zbar-wasm@0.9.12/dist/index.js"></script>
```
::::

:::: step
### Wire up the module

```typescript [app.module.ts]
import { VerifyModule } from 'vc-verification';
import { ZXingScannerModule } from '@zxing/ngx-scanner';
import * as configData from '../assets/config.json';

@NgModule({
  imports: [
    VerifyModule.forChild(configData),
    ZXingScannerModule,
  ],
})
export class AppModule {}
```
::::
:::::

## Using the module

:::: tabs
== Default scan template

Drop `<sb-vc-verification></sb-vc-verification>` into `app.component.html`.

To customize labels/messages, pass an `item` input (`showResult` array of `{title, path}` entries, plus copy strings like `scanNote`, `certificateTitle`, etc.).

`showResult` entries also support a `type: 'date'` formatter and a `removeStr` value-stripping option.

== Service directly

For a fully custom UI, import `VerifyService` from `'vc-verification'` and call `scanSuccessHandler(event)`.

Available methods:

* `enableScanner()`: toggle scanner visibility
* `scanSuccessHandler($event)`: verify scanned data
::::

## Scanners

| Scanner        | Default in    | Notes                                        |
| -------------- | ------------- | -------------------------------------------- |
| `ZXING_QRCODE` | pre-0.0.13    | Deprecated; struggles with large-payload QRs |
| `ZBAR_QRCODE`  | 0.0.13 onward | Handles large payloads better                |

Set via the `scanner_type` property. Override `.vc-btnPrimary` in your stylesheet to change the button color.

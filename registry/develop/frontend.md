---
title: "Sample UI (reference only)"
---

# Sample UI (reference only)

Get the latest code from the Sunbird RC UI repository, an **Angular 10** project. Install dependencies and run.

::: warning
sunbird-rc-ui is a sample: it was last updated in March 2024, runs on Angular 10 (out of support since 2021), and is not tested with Registry {{version:registry}}. Use it as a reference for your own portal, not as a supported product.
:::

[Sunbird RC/sunbird-rc-ui](https://github.com/Sunbird-RC/sunbird-rc-ui)

## Configuration

The app reads its configuration from `src/assets/config`, which you supply: the repository holds only `home.html` there. Example files are in the `ui-config` folder of [demo-education-registry](https://github.com/Sunbird-RC/demo-education-registry/tree/main/ui-config). The [UI README](https://github.com/Sunbird-RC/sunbird-rc-ui#installation--configuration) links that folder into place with a symlink, run from `src/assets/config`: `ln -s <path-to>/ui-config`.

| File          | Defines                                                                                     |
| ------------- | ------------------------------------------------------------------------------------------- |
| `config.json` | API base URL, schema URL and Keycloak settings. The installation page creates it on first run |
| `forms.json`  | The form for each entity, built on [formly.dev](https://formly.dev/)                         |
| `layouts.json`| The public and private profile pages                                                        |
| `search.json` | The discovery page: tabs, filters and result cards                                          |
| `home.html`   | The home page                                                                               |

Main keys in `forms.json` (each form is reached at `/forms/<key>`):

| Key         | Contains                                                                          |
| ----------- | --------------------------------------------------------------------------------- |
| `form`      | `api`, `type` (`entity` or `property:<name>`), `title`, `redirectTo`, `fieldsets` |
| `fieldsets` | `definition` (the schema definition to use) and `fields`                          |
| `fields`    | `name`, `required`, `disabled`, `class`, `validation`, `children`                 |

Main keys in `layouts.json` (each layout is reached at `/profile/<key>`):

| Key      | Contains                                                                   |
| -------- | -------------------------------------------------------------------------- |
| `layout` | `api`, `title`, `blocks`, `headerName`                                     |
| `blocks` | `definition`, `title`, `add` / `addform`, `edit` / `editform`, `multiple`, `fields` |

The [UI README](https://github.com/Sunbird-RC/sunbird-rc-ui#configuration) lists every key.

## Proxy configuration

To avoid CORS locally:

```bash
npm start
```

or

```bash
ng serve --proxy-config proxy.conf.json
```

## Hosting the frontend

As a container (image built from the Angular build output), on a VM, or from blob storage (e.g. S3 behind a CDN).

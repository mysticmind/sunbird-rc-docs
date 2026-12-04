---
title: "File Storage API"
---

# File Storage API {{status:registry-file-storage}}

File Storage APIs upload files for a record, such as documents or HTML templates, and retrieve or delete them later. The files are stored in [MinIO](https://min.io/) or another S3-compatible store.

::: info Turn it on
Set `filestorage_enabled=true` and the `filestorage_*` variables (see [Environment Variable Reference](/registry/configure/environment-variables#file-storage)). The Docker Compose example does not include MinIO.
:::

Unless the schema's `roles` include `anonymous`, the caller must own the record or have one of the schema's `roles`; attestors of the entity type can also read files.

- [Upload a file](/registry/api-reference/file-storage-api/upload-a-file)
- [Get an uploaded file](/registry/api-reference/file-storage-api/get-uploaded-file)
- [Delete files](/registry/api-reference/file-storage-api/delete-a-file-multiple-files)

---
title: "Get an entity"
description: "Returns the records of an entity type that the caller owns"
---

# Get an entity

<ApiVersion spec="registry-api" />

Returns the records of an entity type that the caller owns (the records whose `osOwner` contains the token's user), in pages. Send the owner's token: see [Generate token](/registry/api-reference/registry/authenticating-as-an-entity).

<ApiOperation spec="registry-api" path="/api/v1/{entityName}" method="get" />

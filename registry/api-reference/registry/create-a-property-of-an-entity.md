---
title: "Add a property to an entity"
description: "Adds an item to a property of an existing record"
---

# Add a property to an entity

<ApiVersion spec="registry-api" />

Adds a value to a property of an existing record, for example a new item to an array property such as `education`. The path after the record's ID names the property.

## Create a property in already existing entity

<ApiOperation spec="registry-api" path="/api/v1/{entityName}/{entityId}/{property}" method="post" />

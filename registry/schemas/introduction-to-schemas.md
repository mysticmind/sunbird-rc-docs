---
title: "Introduction To Schemas"
---

# Introduction To Schemas

Each registry stores data as entities. The examples in these guides use two entity types, `Teacher` and `Student`:

| Entity      | Fields                                              | Required                                 |
| ----------- | --------------------------------------------------- | ---------------------------------------- |
| **Teacher** | `name`, `phoneNumber`, `email`, `subject`, `school` | `name`, `phoneNumber`, `email`, `school` |
| **Student** | `name`, `phoneNumber`, `email`, `school`            | all four                                 |

`subject` on a Teacher is one of Math, Hindi, English, History, Geography, Physics, Chemistry, Biology.

::: info
Setting `school` on a Student makes a claim — that the student attends that school — which can be attested by a teacher from the same school.
:::


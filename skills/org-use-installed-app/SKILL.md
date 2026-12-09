---
name: org-use-installed-app
description: "Run an installed LastDB app against the exact organization database and verify that reads and writes use that binding."
---

# Use installed app

1. Find the intended organization database with `people db list` and inspect it with `people db show "$database_id"`. Confirm the organization and the current member role.
2. Read the saved app binding with `people db app-binding "$org_name" "$app_id"`. Check its database ID and command against the intended database and the installed app.
3. Run `org "$org_name" "$app_id" ...` with the app's documented arguments. To select the installed Org launcher explicitly, use `lastdb app run org org "$org_name" "$app_id" ...`. Org supplies the database binding to the app.
4. First verify the context with a supported read of a known record. After a write, read back from the same binding. Treat an app's pending shared proposal as pending.

An unbound launcher is not a substitute for a missing organization binding. Resolve the binding before mutating records.

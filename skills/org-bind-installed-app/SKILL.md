---
name: org-bind-installed-app
description: "Prepare an installed LastDB app for a verified organization database and save its local Org launcher binding."
---

# Bind installed app

1. Resolve the existing organization using `people db list` and `people db show "$database_id"`. Confirm the member's grant, the app's installation, and the intended database before making an attachment.
2. Use `people db app-binding "$org_name" "$app_id"` to inspect any current binding. Preserve a working binding for the target database.
3. For an authorized new binding, run `people db attach-app "$database_id" "$app_id" --org "$org_name"`. Use `--command` only when selecting a verified installed command. On a member node, wait for the shared database and its schemas to arrive before saving the binding.
4. Read `people db app-binding "$org_name" "$app_id"` again and run a documented read-only app command through `org "$org_name" "$app_id" ...`. For example, after `people db attach-app work brain`, run `org work brain get project-note`. `org work brain --help` lists the app's commands; put app flags after the command, not directly after the app ID.

People manages membership, grants, and invitations. A binding selects the database to use on the current node. It does not alter a member's grant.

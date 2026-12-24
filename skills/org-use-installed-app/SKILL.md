---
name: org-use-installed-app
description: "Run an installed LastDB app against the exact organization database and verify that reads and writes use that binding."
---

# Use installed app

1. Find the intended organization database with `people db list` and inspect it with `people db show "$database_id"`. Confirm the organization and the current member role.
2. Read the saved app binding with `people db app-binding "$org_name" "$app_id"`. Check its database ID and command against the intended database and the installed app.
3. Run `org "$org_name" "$app_id" ...` with the app's documented arguments. To select the installed Org launcher explicitly, use `lastdb app run org org "$org_name" "$app_id" ...`. Org supplies the database binding to the app.
4. First verify the context with a supported read of a known record. After a write, read back from the same binding. Treat an app's pending shared proposal as pending.

## Example

For an organization saved as `work` with a Brain binding:

```sh
org work brain --help                        # Brain's commands
org work brain get --help                    # help for one command
org work brain get project-note              # read a known record
org work brain get project-note --json       # app flags follow the app's command
```

The form is `org [org flags] <org> <app> <app command> [app flags]`. Org's own flags (`--data-dir`, `--lastdb`) go before the organization name. Everything after `<app>` goes to the app, including a leading `--help` or `-h`. Put other app flags after the app's command: `org work brain --json` fails because `--json` is in the command position. `org --help` shows the launcher's help.

A wrong organization name reports the database names that People has saved. `has no binding for` means no binding is saved for that organization and app.

An unbound launcher is not a substitute for a missing organization binding. Resolve the binding before mutating records.

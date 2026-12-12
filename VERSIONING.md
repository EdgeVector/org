# Org compatibility contract

The registry-installed Python Org launcher is a stable app, at 2.x. Its release follows the [common LastDB app versioning policy](https://github.com/EdgeVector/lastdb/blob/main/docs/app-versioning.md).

A `stable` registry channel is a distribution lane. It does not change the app's declared stability or compatibility promise.

## Supported public contract

- `org ORG APP ...` resolves an installed app's saved organization database binding through People's `db app-binding` command and delegates the remaining arguments to LastDB's database-bound app launcher.
- The launcher preserves command arguments, target database selection and the delegated command's exit behavior. Missing dependencies or bindings fail without selecting another database.
- People owns the durable database bindings, invitations and publisher-signed grants. Org does not introduce a separate record model or a birth policy. Compatible upgrades preserve existing bindings and access boundaries.

The supported People range is `^2.0.0`. Org declares `"app_api_version": 2` and runs only on a LastDB node that speaks the strict API contract (API 65, app API 2, LastDB SDK 2.0.3); the node registers no app that declares another version. Hosted sharing requires relay revision 7. Native installation handles missing dependencies and approval of installed dependency upgrades.

Org 2.0 moves the supported People major from 1 to 2. People 2.0 makes and checks contacts itself: `people contact` makes this node's contact, and `people person add --contact` accepts only that contact. A contact file from the LastDB command line is refused, and LastDB removes its contact commands. Org runs no LastDB contact command. The launcher's commands, arguments and exit behavior are unchanged, and saved bindings stay valid. Org 2.0 no longer installs beside People 1.x, and a change of the supported dependency major is a major release under the rule below.

An incompatible launcher, binding or dependency-major change requires a major release. Compatible additions are minor releases; compatible fixes, documentation and release tooling are patches.

## Version sources and release evidence

`lastdb-app.json` is the registry launcher's sole release-version producer, so `app-versioning.json` declares no additional sources.

The existing required workflow checks the source and manifest, then runs the Python launcher with accepted People and stock Brain on an isolated loopback session. It exercises saved bindings, database isolation and direct member publication with the owner offline. Review those actual results before publication; the source alignment check is separate evidence.

## Todo item API

Authenticate with a Bearer access token. Items expose their stable integer
`id`, including in nested todo list responses.

| Method | Path | Behavior |
| --- | --- | --- |
| GET | `/todoitems/` | List your items |
| POST | `/todoitems/` | Create an item with `todolist` (parent ID), `name` and optional item fields |
| GET | `/todoitems/{id}/` | Retrieve your item |
| PUT / PATCH | `/todoitems/{id}/` | Replace / update editable fields |
| DELETE | `/todoitems/{id}/` | Delete your item |

The parent must belong to the authenticated user and cannot be changed after
creation. PUT requires the parent and name; PATCH accepts individual fields.
Description, completion status and due date are optional. Other users' items
are not listed or addressable; an inaccessible parent is a validation error.

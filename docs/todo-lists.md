## Todo list writes

Send nested items in an application/json request to POST /todolists/.
The authenticated user owns the list; the parent list is assigned by the server.
Nested Python dictionary strings in form requests are no longer accepted.
PUT and PATCH /todolists/<id>/ update list fields only and preserve existing
items and ownership. Nested item updates return HTTP 400 until an explicit
item update contract is available.

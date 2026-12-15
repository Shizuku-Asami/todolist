# Container deployment

Requires the modern Poetry lock and production settings changes. Build using
Docker or rootless Podman (replace docker with podman in the examples).

```sh
docker build -t todolist:local .
docker volume create todolist-data
```

The image runs as UID/GID 10001 with no development dependencies.
The base image is pinned by digest; review and refresh that digest regularly.

Create a private environment file outside the repository (replace the key):

```dotenv
SECRET_KEY=replace-with-a-strong-unique-secret
DATABASE_URL=sqlite:////data/todolist.sqlite3
ALLOWED_HOSTS=localhost
```

Ensure the data volume is writable by UID 10001 (with rootless Podman,
account for its user namespace). Run migrations as a separate step:

```sh
docker run --rm --env-file /path/to/todolist.env \
  -v todolist-data:/data todolist:local python manage.py migrate --noinput
```

For PostgreSQL, supply the database URL instead and provision the database
separately. Do not run migrations concurrently across replicas.

Production settings redirect HTTP to HTTPS. For direct TLS, mount a readable
certificate and private key directory, and override the default command:

```sh
docker run --rm --env-file /path/to/todolist.env \
  -v todolist-data:/data -v /path/to/tls:/tls:ro \
  -p 127.0.0.1:8443:8000 todolist:local \
  uvicorn todolist.asgi:application --host 0.0.0.0 --port 8000 \
    --ssl-keyfile /tls/key.pem --ssl-certfile /tls/cert.pem
```

For a reverse proxy, configure trusted proxy headers and Django HTTPS
recognition explicitly; never trust arbitrary client-supplied forwarded
headers. Arrange static-file serving and backups separately.
No deployment or migration against existing production data is implicit.

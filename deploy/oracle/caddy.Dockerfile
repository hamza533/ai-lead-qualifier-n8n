# Caddy with the rate-limit plugin (github.com/mholt/caddy-ratelimit), pinned to a commit
# because the project has no recent release tag. DECISIONS 65.
FROM caddy:2.10-builder AS build
RUN xcaddy build --with github.com/mholt/caddy-ratelimit@5625512f24f6f59d6f64fb3aafe5eecff0b286db

FROM caddy:2.10
COPY --from=build /usr/bin/caddy /usr/bin/caddy

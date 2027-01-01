# Dev image: docker-compose.yml bind-mounts the source and the Vite dev
# server hot-reloads on save. node_modules stays in the image (a named
# volume in compose).
FROM docker.io/library/node:24-slim
WORKDIR /app
COPY package.json package-lock.json ./
# umask 0: whoever you are on the host, the container can write to node_modules
RUN umask 0 && npm ci
EXPOSE 3000
# docker-compose.yml sets the user, which depends on the host.
# nosemgrep: dockerfile.security.missing-user.missing-user
CMD ["npx", "vite"]

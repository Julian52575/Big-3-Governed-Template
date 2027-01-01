# Dev image: docker-compose.yml bind-mounts the source and nodemon restarts
# on every save. node_modules stays in the image (a named volume in compose).
FROM docker.io/library/node:24-slim
WORKDIR /app
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssl \
 && rm -rf /var/lib/apt/lists/*
COPY package.json package-lock.json ./
# umask 0: whoever you are on the host, the container can write to node_modules
RUN umask 0 && npm ci
COPY prisma.config.ts ./
COPY prisma ./prisma
RUN umask 0 && npx prisma generate
EXPOSE 3000
# docker-compose.yml sets the user, which depends on the host.
# nosemgrep: dockerfile.security.missing-user.missing-user
CMD ["sh", "-c", "npx prisma migrate deploy && exec npm run dev"]

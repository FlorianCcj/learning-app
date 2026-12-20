FROM node:26-slim AS build

RUN npm install -g pnpm@12.29.0

WORKDIR /app
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile

COPY . .
# public/ has no file yet, so git does not keep it.
RUN mkdir -p public && pnpm build

# Final image: only the traced files, no package manager, and an unprivileged user.
FROM node:26-slim

RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/* \
  && rm -rf /usr/local/lib/node_modules /usr/local/bin/npm /usr/local/bin/npx

WORKDIR /app
COPY --from=build --chown=node:node /app/.next/standalone ./
COPY --from=build --chown=node:node /app/.next/static ./.next/static
COPY --from=build --chown=node:node /app/public ./public

ENV NODE_ENV=production HOSTNAME=0.0.0.0 WEB_PORT=3000
USER node
EXPOSE 3000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --start-interval=1s \
  CMD ["node", "-e", "fetch(`http://127.0.0.1:${process.env.WEB_PORT}/`).then(r => process.exit(r.ok ? 0 : 1), () => process.exit(1))"]
CMD ["sh", "-c", "PORT=${WEB_PORT} exec node server.js"]

# Last, so that a new version does not rebuild the layers above (D-122).
ARG APP_VERSION=dev
ARG APP_COMMIT=
ARG APP_BUILD_DATE=
ENV APP_VERSION=${APP_VERSION} APP_COMMIT=${APP_COMMIT}
LABEL org.opencontainers.image.title="learning-app-web" \
  org.opencontainers.image.version="${APP_VERSION}" \
  org.opencontainers.image.revision="${APP_COMMIT}" \
  org.opencontainers.image.created="${APP_BUILD_DATE}"

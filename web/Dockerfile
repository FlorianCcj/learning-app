FROM node:26-alpine

RUN npm install -g pnpm@12.29.0

WORKDIR /app
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile

COPY . .
RUN pnpm build

ENV WEB_PORT=3000
EXPOSE 3000
CMD ["sh", "-c", "pnpm start -p ${WEB_PORT}"]

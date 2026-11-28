FROM node:24-alpine AS build

WORKDIR /app

COPY package.json package-lock.json ./
COPY runtime/package.json ./runtime/package.json
RUN npm ci --ignore-scripts --no-audit --no-fund

COPY runtime/tsconfig.json ./runtime/tsconfig.json
COPY runtime/src ./runtime/src
COPY runtime/tests ./runtime/tests

RUN npm --workspace @glaciereq/akos-runtime run ci

FROM node:24-alpine AS runtime

ENV NODE_ENV=production
ENV HOST=0.0.0.0
ENV PORT=8787

WORKDIR /app

COPY --from=build --chown=node:node /app/runtime/package.json ./package.json
COPY --from=build --chown=node:node /app/runtime/dist ./dist

USER node

EXPOSE 8787

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:8787/health').then(r=>{if(!r.ok)process.exit(1)}).catch(()=>process.exit(1))"

CMD ["node", "dist/src/index.js"]

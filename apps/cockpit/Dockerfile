# Written for Kone Tshivhinda by OpenAI Codex (GPT-6) on 2026-09-25 — Reproducible local cockpit
# Modified by Kone Tshivhinda (OpenAI Codex GPT-6) on 2026-09-25 - Recovery verification
# Modified by Kone Tshivhinda (Qoder) on 2026-12-09 - Refresh the node 24-alpine digest (advisory Dependabot batch #111)
FROM node:24-alpine@sha256:c20202e30389495313c0525dea9595a486ff2b09dda6bdf40bf95706e2498a54 AS build
ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /workspace
RUN npm install --global pnpm@11.17.0
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY apps/cockpit/package.json apps/cockpit/package.json
RUN pnpm install --frozen-lockfile
COPY apps/cockpit apps/cockpit
RUN pnpm --dir apps/cockpit build

FROM node:24-alpine@sha256:c20202e30389495313c0525dea9595a486ff2b09dda6bdf40bf95706e2498a54 AS runtime
ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1
ENV HOSTNAME=0.0.0.0
ENV PORT=3100
WORKDIR /app
COPY --from=build --chown=node:node /workspace/apps/cockpit/.next/standalone ./
COPY --from=build --chown=node:node /workspace/apps/cockpit/.next/static ./apps/cockpit/.next/static
USER node
EXPOSE 3100
CMD ["node", "apps/cockpit/server.js"]

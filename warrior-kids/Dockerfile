FROM node:22-alpine
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund && mkdir -p /app/work/logs && chown -R node:node /app
COPY --chown=node:node server.mjs ./
COPY --chown=node:node src/simulation.js src/tracks.js src/powerups.js ./src/
COPY --chown=node:node dist ./dist
USER node
ENV NODE_ENV=production PORT=8787 HOST=0.0.0.0
EXPOSE 8787
CMD ["node", "server.mjs"]

# Stage 1: Build the frontend
FROM oven/bun:alpine AS builder

WORKDIR /app

# Copy package info and install dependencies
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile

# Copy the rest of the frontend source
COPY . .

# Build the project
RUN bun run build

# Stage 2: Serve with Nginx
FROM nginx:alpine

# Replace the default nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy built assets from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

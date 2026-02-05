# Stage 1: Build stage
FROM node:18-alpine as build-stage

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

# Stage 2: Production stage

FROM nginx:stable-alpine as production-stage



# Copy the built app from the build stage to nginx

COPY --from=build-stage /app/dist /usr/share/nginx/html



# Add custom nginx config for SPA routing and API proxying

COPY nginx.conf /etc/nginx/conf.d/default.conf



EXPOSE 80



CMD ["nginx", "-g", "daemon off;"]

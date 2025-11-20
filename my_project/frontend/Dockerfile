# Stage 1: Build the React application
ARG DOCKER_MIRROR_REGISTRY=docker.1ms.run
FROM ${DOCKER_MIRROR_REGISTRY}/node:20-alpine as build

WORKDIR /app

# 复制 package.json
COPY package*.json ./

# 安装依赖
RUN npm config set registry https://registry.npmmirror.com
RUN npm install

# 复制源代码
COPY . .

# ---------------------------------------------------
# 👇👇👇 【核心修改】请务必插入下面这 2 行 👇👇👇
# ---------------------------------------------------
ARG VITE_API_BASE_URL
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
# ---------------------------------------------------

# Build the application
RUN npm run build

# Stage 2: Serve the application with Nginx
FROM nginx:1.27-alpine

# Copy the build output
COPY --from=build /app/dist /usr/share/nginx/html

# Copy nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port 80
EXPOSE 80

# Start Nginx
CMD ["nginx", "-g", "daemon off;"]
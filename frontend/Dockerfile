# ============================================================
# 大学成绩管理系统 - 前端镜像（Node 构建 + Nginx 托管）
#   阶段一：Node 24 + pnpm 构建 Vue 3 静态资源
#   阶段二：Nginx 托管 dist 目录，处理 SPA History 路由与 /api 反向代理
# 构建命令（在 frontend 目录下）：docker build -t grade-management-frontend:1.0.0 .
# ============================================================

# ---------- 阶段一：Node 构建 ----------
FROM node:24-alpine AS builder
WORKDIR /app

# 安装与本地锁文件一致的 pnpm（pnpm 11 需要 Node >= 22.13）
RUN npm install -g pnpm@11.7.0

# 先复制依赖清单，利用 Docker 层缓存安装依赖
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

# 复制源码并执行生产构建（产物输出到 /app/dist）
COPY . .
RUN pnpm build

# ---------- 阶段二：Nginx 托管 ----------
FROM nginx:stable-alpine
WORKDIR /usr/share/nginx/html

# 自定义 Nginx 配置：History 模式回退 + /api 反向代理到 backend:8080
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 复制构建产物
COPY --from=builder /app/dist ./

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1

CMD ["nginx", "-g", "daemon off;"]

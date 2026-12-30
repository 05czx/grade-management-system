# 大学成绩管理系统 Docker 部署指南

## 1. 部署架构

```text
                 宿主机（浏览器）
                        │  http://localhost（WEB_PORT，默认 80）
                        ▼
              ┌─────────────────────┐
              │  frontend（Nginx）  │  静态资源 + History 路由回退
              │  容器端口 80        │  /api/ 反向代理 ──► backend:8080
              └─────────┬───────────┘
                        │ grade_management_net（bridge 网络）
                        ▼
              ┌─────────────────────┐
              │  backend（Java 17） │  Spring Boot 4 + MyBatis-Plus
              │  容器端口 8080      │  环境变量注入数据库连接与 JWT 密钥
              └─────────┬───────────┘
                        │ 服务名 mysql:3306
                        ▼
              ┌─────────────────────┐
              │  mysql（MySQL 8.0） │  数据卷 mysql_data 持久化
              │  容器端口 3306      │  首次启动自动执行 01_schema.sql、02_data.sql
              └─────────────────────┘
```

- 容器之间通过自定义网络 `grade_management_net` 互通，后端与 Nginx 通过服务名 `mysql`、`backend` 访问；
- MySQL 数据通过命名卷 `grade_management_mysql_data` 持久化，`docker compose down` 不会丢失数据；
- 后端镜像采用多阶段构建（Maven 构建 → JRE 运行），前端镜像采用多阶段构建（Node 构建 → Nginx 托管）。

## 2. 文件清单

| 文件 | 说明 |
|---|---|
| `docker-compose.yml` | 编排三个服务：`mysql`、`backend`、`frontend` |
| `backend/Dockerfile` | 后端多阶段构建（`maven:3.9-eclipse-temurin-17` → `eclipse-temurin:17-jre`） |
| `backend/settings.xml` | Docker 构建阶段使用的 Maven 配置（阿里云公共镜像，加速依赖下载） |
| `backend/.dockerignore` | 排除 `target`、`.idea` 等 |
| `frontend/Dockerfile` | 前端多阶段构建（`node:24-alpine` + pnpm 构建 → `nginx:stable-alpine` 托管） |
| `frontend/.dockerignore` | 排除 `node_modules`、`dist` 等 |
| `frontend/nginx.conf` | SPA History 模式回退、`/api` 反向代理、静态资源缓存 |
| `.env.example` | 环境变量示例（端口、数据库账号、JWT 密钥等） |
| `sql/01_schema.sql`、`sql/02_data.sql` | 建表脚本与测试数据，挂载到 MySQL 初始化目录 |

## 3. 前置条件

- 安装 **Docker Desktop**（Windows / macOS）或 Docker Engine + Compose 插件（Linux）；
- 使用 Compose V2（命令为 `docker compose`，而非旧版 `docker-compose`）；
- 建议为 Docker 分配足够内存（如 4GB 以上）；
- 如果本机已有服务占用 80 / 8080 / 3306 等端口，请参考第 6 节修改 `WEB_PORT`、`BACKEND_PORT`、`MYSQL_HOST_PORT`（默认端口已避开 3306 与 8080：前端 80、后端 18080、MySQL 13306）。

## 4. 启动命令

在项目根目录（`docker-compose.yml` 所在目录）执行：

```powershell
# 1) 可选：复制环境变量示例并按需修改（不创建 .env 也可以使用默认值启动）
Copy-Item .env.example .env

# 2) 构建镜像并后台启动全部服务（首次构建需要拉取基础镜像，耗时较长）
docker compose up -d --build

# 3) 查看服务状态（首次等待 MySQL 初始化 + 后端健康检查通过）
docker compose ps

# 4) 查看容器日志（排查启动问题）
docker compose logs -f backend
docker compose logs -f mysql
docker compose logs -f frontend
```

### 访问方式（默认配置）

| 服务 | 地址 | 说明 |
|---|---|---|
| 前端系统 | <http://localhost> | Nginx 托管 Vue 3，`/api` 由 Nginx 代理到后端 |
| 后端健康检查 | <http://localhost:18080/api/health> | 直接访问后端（可选） |
| 后端接口 | <http://localhost:18080/api/...> | 直接访问后端（可选） |
| MySQL | `localhost:13306` | 本机调试用，账号 `grade_app` / `GradeApp@2026`；root 密码 `GradeRoot@2026` |

> 若在 `.env` 中修改了 `WEB_PORT`（例如 8088），前端访问地址为 `http://localhost:8088`。

### 演示账号（密码均为 `123456`）

| 角色 | 账号 |
|---|---|
| 管理员 | `admin` |
| 教师 | `T1001`（张明华）、`T1002`（李静）、`T1003`（赵晓梅）、`T1004`（王雅琪）、`T1005`（陈立新） |
| 学生 | `2023010101` ~ `2023030205`（学号，数据见 `student` 表） |

## 5. 环境变量

`docker-compose.yml` 支持通过同目录 `.env` 覆盖以下变量（未配置时使用默认值）：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `MYSQL_ROOT_PASSWORD` | `GradeRoot@2026` | MySQL root 密码 |
| `MYSQL_DATABASE` | `grade_management` | 数据库名 |
| `DB_USERNAME` | `grade_app` | 业务数据库账号（不要设为 root） |
| `DB_PASSWORD` | `GradeApp@2026` | 业务数据库密码 |
| `JWT_SECRET` | `grade-management-jwt-secret-key-2025-2026-please-change-in-production` | JWT 签名密钥（≥32 字节） |
| `JAVA_OPTS` | `-Xms256m -Xmx512m -Dfile.encoding=UTF-8` | 后端 JVM 参数 |
| `WEB_PORT` | `80` | 前端宿主机端口 |
| `BACKEND_PORT` | `18080` | 后端宿主机端口 |
| `MYSQL_HOST_PORT` | `13306` | MySQL 宿主机端口 |

## 6. 常用运维命令

```powershell
# 停止服务（保留容器与数据卷）
docker compose stop

# 停止并删除容器与网络（保留 MySQL 数据卷）
docker compose down

# 停止并删除容器 + 数据卷（清空数据库；下次启动会重新执行建表与测试数据 SQL）
docker compose down -v

# 修改代码后重新构建并重启（如后端/前端代码变更）
docker compose up -d --build

# 仅重启某个服务
docker compose restart backend

# 进入后端容器查看日志/排查
docker compose logs --tail=200 backend

# 在容器内手动执行 SQL 脚本（数据卷已初始化但不希望删除数据卷时）
docker compose exec -T mysql mysql -uroot -pGradeRoot@2026 grade_management < sql\02_data.sql
```

> **数据库初始化说明**：`sql/01_schema.sql` 与 `sql/02_data.sql` 仅在 MySQL 数据卷**首次创建（为空）**时自动执行。如果已启动过并修改了 SQL，请执行 `docker compose down -v` 后重新 `docker compose up -d --build`，或使用上面的 `docker compose exec` 手动导入。

## 7. 常见问题

1. **Docker Desktop 提示端口被占用 / 启动失败**
   - 80 端口被占用：在 `.env` 中设置 `WEB_PORT=8088`，访问 `http://localhost:8088`；
   - 18080 / 13306 被占用：分别修改 `BACKEND_PORT`、`MYSQL_HOST_PORT`。
2. **后端一直未启动 / 健康检查失败**
   - MySQL 首次初始化需要约 20~60 秒，等待 `mysql` 状态变为 `healthy` 后 `backend` 才会启动；
   - 执行 `docker compose logs backend` 查看是否数据库连接失败或端口冲突；
   - 确认 `.env` 中 `DB_USERNAME` 不为 `root`（MySQL 镜像不允许将 `MYSQL_USER` 设为 root）。
3. **前端页面能打开但接口 404 / 502**
   - 确认 `backend` 服务已 `healthy`（`docker compose ps`）；
   - `nginx.conf` 中 `proxy_pass http://backend:8080;` 末尾不要加 `/`，否则 `/api` 前缀会被去掉；
   - 查看 `docker compose logs frontend` 与 `docker compose logs backend`。
4. **拉取基础镜像很慢**
   - 可在 Docker Desktop 设置中配置国内镜像加速器（如阿里云容器镜像服务提供的加速地址），或为 Docker 配置代理；
   - 首次构建会下载 Maven 依赖与 npm 依赖，后续有缓存会快很多。
5. **时区问题**
   - 三个服务均已设置 `TZ=Asia/Shanghai`，MySQL 启动参数指定 `--default-time-zone=+08:00`，后端 JDBC 连接串使用 `serverTimezone=Asia/Shanghai`。
6. **生产环境安全提示**
   - 请务必修改 `.env` 中默认的数据库密码与 `JWT_SECRET`，不要将 `.env` 提交到 GitHub（已加入 `.gitignore`）。

## 8. 实际部署验证记录（2026-12-30）

本项目已在以下环境完成 Docker 实际部署验证：

- 宿主系统：Windows 11；Docker Desktop 29.10.2（WSL 3.0.5、Docker Compose v5.8.1）；
- 基础镜像拉取：Docker Desktop 已配置国内镜像加速（`%USERPROFILE%\.docker\daemon.json` 的 `registry-mirrors`：daocloud、1ms、1panel、xuanyuan）；
- 后端构建加速：`backend/Dockerfile` 的 Maven 构建阶段使用 `backend/settings.xml`（阿里云公共镜像 `https://maven.aliyun.com/repository/public`）；
- 部署命令：`docker compose up -d --build`，三个容器均成功构建并启动：

| 容器 | 状态 | 端口映射 |
|---|---|---|
| grade-management-mysql-1 | healthy | 13306→3306 |
| grade-management-backend-1 | healthy | 18080→8080 |
| grade-management-frontend-1 | healthy | 80→80 |

验证结果：

- `http://localhost/api/health` 与 `http://localhost:18080/api/health` 均返回 `UP`；
- 前端 `http://localhost` 正常加载（Nginx 托管 index.html 与带 hash 的静态资源）；
- 通过 Nginx 代理登录 `admin / 123456` 返回 HTTP 200（角色 ADMIN），调用 `/api/admin/grades/page` 返回总数为 173 的成绩分页数据；
- SPA History 路由 `http://localhost/teacher/grades` 正常回退到 index.html；
- MySQL 容器内已自动执行 `sql/01_schema.sql`、`sql/02_data.sql`：36 个用户、30 名学生、173 条成绩（其中已通过 148 条）。

> 提示：`sql/*.sql` 只在 MySQL 数据卷（`grade_management_mysql_data`）首次为空时执行；`docker compose down` 保留数据，`docker compose down -v` 会删除数据卷并重新初始化。

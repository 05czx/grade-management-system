# 大学成绩管理系统

基于 **Spring Boot 4 + Vue 3** 的高校成绩管理系统课程设计项目，支持管理员、教师、学生三类角色，覆盖成绩录入、审核、查询、统计与基础数据管理等核心业务，并提供 Docker Compose 一键部署方案。

> GitHub 仓库：<https://github.com/05czx/grade-management-system>

## 功能概览

| 角色 | 功能 |
|---|---|
| 管理员（ADMIN） | 基础数据管理（专业 / 班级 / 课程 / 用户）、多条件分页查询成绩、成绩审核（通过 / 驳回）、成绩统计与 CSV 导出 |
| 教师（TEACHER） | 查询本人授课教学班与学生名单、录入/修改平时与期末成绩（自动计算总评 40% + 60%）、提交审核 |
| 学生（STUDENT） | 查看本人成绩单、GPA（4.0 制）、成绩分布与学期趋势图（ECharts） |

## 技术栈

- 后端：Spring Boot 4.2.1、MyBatis-Plus 3.5.19、Spring Security、JJWT 0.12.6、MySQL 8.0、Maven、Java 17
- 前端：Vue 3.5、Vite 8、Element Plus 2.14、Pinia、Vue Router 4、Axios、ECharts 6
- 部署：Docker / Docker Compose / Nginx

## 项目结构

```text
.
├── backend/                 # Spring Boot 后端（Maven 项目）
│   ├── Dockerfile
│   └── src/main/java/com/university/grade/   # controller/service/mapper/entity/dto/vo/config/security/utils
├── frontend/                # Vue 3 前端（Vite 项目）
│   ├── Dockerfile
│   ├── nginx.conf
│   └── src/                 # api/components/layout/router/stores/utils/views
├── sql/                     # 01_schema.sql 建表脚本、02_data.sql 测试数据
├── docs/                    # 部署文档、页面截图、报告生成脚本
├── 提交材料/                # 设计报告、AI 使用说明与对话记录、源码压缩包
├── docker-compose.yml       # MySQL + 后端 + Nginx 前端 一键编排
├── .env.example             # 环境变量示例
└── README.md
```

## 本地运行

1. 准备 MySQL 8（默认连接：`localhost:3306`，库名 `grade_management`，`root / 051220CZXczx@`，可用环境变量 `DB_HOST`、`DB_PORT`、`DB_NAME`、`DB_USERNAME`、`DB_PASSWORD` 覆盖）：

```powershell
mysql -u root -p --default-character-set=utf8mb4 -e "source sql/01_schema.sql"
mysql -u root -p --default-character-set=utf8mb4 -e "source sql/02_data.sql"
```

2. 启动后端（Java 17 + Maven 3.9）：

```powershell
cd backend
mvn -DskipTests package
java -jar target/grade-management-backend-1.0.0.jar
```

也可以在 IDEA 中打开 `backend` 并运行 `com.university.grade.GradeManagementApplication`。

3. 启动前端（Node.js >= 22.13 + pnpm 11）：

```powershell
cd frontend
pnpm install
pnpm dev
```

4. 浏览器访问 <http://localhost:5173>。

## Docker 一键部署

安装 Docker Desktop（Compose V2）后，在项目根目录执行：

```powershell
Copy-Item .env.example .env   # 可选：修改数据库密码、JWT 密钥与端口
docker compose up -d --build  # 首次构建需下载依赖
docker compose ps
```

- 前端：<http://localhost>（默认宿主机 80 端口，可用 `WEB_PORT` 修改）
- 后端健康检查：<http://localhost:18080/api/health>
- MySQL：`localhost:13306`（默认账号见 `.env.example`）

`sql/` 下的建表与测试数据脚本会在 MySQL 数据卷首次初始化时自动执行。详细说明见 [docs/DOCKER_DEPLOY.md](docs/DOCKER_DEPLOY.md)。

> 已在 Windows 11 + Docker Desktop 29.10.2（WSL 3.0.5 / Compose v5.8.1）环境实际部署验证：`docker compose up -d --build` 后 mysql、backend、frontend 三个容器均为 `healthy`，通过 <http://localhost> 登录与接口访问正常。后端构建阶段使用 `backend/settings.xml`（阿里云 Maven 镜像）加速依赖下载。

## 演示账号（密码均为 `123456`）

| 角色 | 账号 |
|---|---|
| 管理员 | `admin` |
| 教师 | `T1001`（张明华）、`T1002`（李静）、`T1003`（赵晓梅）、`T1004`（王雅琪）、`T1005`（陈立新） |
| 学生 | `2023010101` ~ `2023030205`（如 `2023010101` 王浩然） |

## 文档与截图

- 设计报告（Word）：`提交材料/大学成绩管理系统-设计报告.docx`
- AI 使用说明与对话记录：`提交材料/AI使用说明与对话记录.md`
- 部署指南：[docs/DOCKER_DEPLOY.md](docs/DOCKER_DEPLOY.md)
- 页面截图目录：[docs/screenshots](docs/screenshots)

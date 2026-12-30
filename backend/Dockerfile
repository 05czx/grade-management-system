# ============================================================
# 大学成绩管理系统 - 后端镜像（多阶段构建）
#   阶段一：Maven + JDK 17 编译打包
#   阶段二：OpenJDK 17 运行（仅包含 JRE 与可执行 Jar）
# 构建命令（在 backend 目录下）：docker build -t grade-management-backend:1.0.0 .
# ============================================================

# ---------- 阶段一：Maven 构建 ----------
FROM maven:3.9-eclipse-temurin-17 AS builder
WORKDIR /build

# 先复制 pom.xml 与 Maven 镜像配置，利用 Docker 层缓存
COPY settings.xml ./
COPY pom.xml ./

# 复制源码并打包（使用阿里云 Maven 镜像加速；容器内跳过单元测试以缩短构建时间）
COPY src ./src
RUN mvn -B -ntp -s settings.xml -DskipTests package

# ---------- 阶段二：OpenJDK 运行 ----------
FROM eclipse-temurin:17-jre
WORKDIR /app

ENV TZ=Asia/Shanghai \
    JAVA_OPTS="-Xms256m -Xmx512m -Dfile.encoding=UTF-8"

# 安装 curl（用于容器健康检查）与 tzdata，并设置时区
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl tzdata \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo $TZ > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

# 从构建阶段复制可执行 Jar
COPY --from=builder /build/target/grade-management-backend-1.0.0.jar app.jar

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=5 \
    CMD curl -fsS http://localhost:8080/api/health || exit 1

# 通过 sh -c 支持 JAVA_OPTS 环境变量调整 JVM 参数；exec 让 Java 进程成为 PID 1
ENTRYPOINT ["sh", "-c", "exec java $JAVA_OPTS -jar /app/app.jar"]

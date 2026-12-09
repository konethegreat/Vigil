# Written for Kone Tshivhinda by OpenAI Codex (GPT-6) on 2026-09-25 — Java core build and runtime
# Modified by Kone Tshivhinda (OpenAI Codex GPT-6) on 2026-09-25 - Recovery verification
# Modified by Kone Tshivhinda (Qoder) on 2026-10-31 - Match the Gradle wrapper version (9.8.2)
# Modified by Kone Tshivhinda (Hermes Agent) on 2026-12-01 - Align Gradle 9.9.1 and eclipse-temurin 25-jre digest
FROM gradle:9.9.3-jdk25@sha256:eac075c62b05b8129307dace8bdfd5da4e7c9c87ef0fc896324ef1608bab8742 AS build
WORKDIR /workspace
COPY build.gradle.kts settings.gradle.kts gradle.properties gradle.lockfile ./
COPY services/core services/core
RUN gradle --no-daemon bootJar

FROM eclipse-temurin:25-jre@sha256:ecdc0adb37bde1a281c4d245a3cd535004b1fc8322d560f5b09463b248c81df0 AS runtime
WORKDIR /app
COPY --from=build /workspace/build/libs/vigil-core-0.1.0.jar app.jar
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=70", "-jar", "app.jar"]

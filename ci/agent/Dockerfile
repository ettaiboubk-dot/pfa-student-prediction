FROM node:24-bookworm-slim AS node
FROM eclipse-temurin:21-jre AS jre
FROM jenkins/inbound-agent:latest-jdk21 AS agent
FROM sonarsource/sonar-scanner-cli:latest AS scanner
FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates libstdc++6 libgomp1 && rm -rf /var/lib/apt/lists/* && useradd -m -u 10001 jenkins
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
COPY --from=jre /opt/java/openjdk /opt/java/openjdk
COPY --from=agent /usr/share/jenkins/agent.jar /opt/agent.jar
COPY --from=scanner /opt/sonar-scanner /opt/sonar-scanner
ENV JAVA_HOME=/opt/java/openjdk PATH="/opt/java/openjdk/bin:/opt/sonar-scanner/bin:${PATH}" LOKY_MAX_CPU_COUNT=2
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm && sed -i 's/^use_embedded_jre=true/use_embedded_jre=false/' /opt/sonar-scanner/bin/sonar-scanner
USER 10001
WORKDIR /home/jenkins
RUN java -version && python -m venv --help >/dev/null && node -v && npm -v && git --version && sonar-scanner --version

# The club's ready-made codespace image: the devcontainer Python image plus arduino-cli,
# the ESP32 core and the libraries, so a student's first codespace opens in about a minute.
# Built by .github/workflows/codespace-image.yml in mustangwayrobots/BotBench only.
FROM mcr.microsoft.com/devcontainers/python:3.12
LABEL org.opencontainers.image.source="https://github.com/mustangwayrobots/BotBench"
LABEL org.opencontainers.image.description="BotBench S3 student codespace"
ARG ARDUINO_CLI_VERSION=1.3.1
RUN curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh \
      | BINDIR=/usr/local/bin sh -s "$ARDUINO_CLI_VERSION"
COPY tools/bb.py /tmp/bb.py
USER vscode
RUN python3 /tmp/bb.py setup
USER root
RUN rm /tmp/bb.py

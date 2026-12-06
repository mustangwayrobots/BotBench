# The club's ready-made codespace image: the devcontainer Python image plus arduino-cli,
# the ESP32 core and the libraries, so a student's first codespace opens quickly.
# Built by .github/workflows/codespace-image.yml in mustangwayrobots/BotBench only.
FROM mcr.microsoft.com/devcontainers/python:3.12
LABEL org.opencontainers.image.source="https://github.com/mustangwayrobots/BotBench"
LABEL org.opencontainers.image.description="BotBench S3 student codespace"
ARG ARDUINO_CLI_VERSION=1.3.1
RUN curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh \
      | BINDIR=/usr/local/bin sh -s "$ARDUINO_CLI_VERSION"
COPY tools/bb.py /tmp/bb.py
USER vscode
# Install, then keep only what the ESP32-S3 needs, all in one layer so the image stays small:
# drop the download cache, the precompiled libraries for the other ESP32 chips, and the
# RISC-V toolchain (the S3 uses the Xtensa one). The empty folders stay so arduino-cli still
# sees the tools as installed.
RUN python3 /tmp/bb.py setup \
 && P=$HOME/.arduino15/packages/esp32/tools \
 && echo "Before:" && du -sh $HOME/.arduino15 $HOME/.arduino15/staging $P/* 2>/dev/null || true \
 && rm -rf $HOME/.arduino15/staging \
 && for d in $P/esp32-arduino-libs/*/*/; do case "$(basename "$d")" in esp32s3) ;; *) rm -rf "$d" ;; esac; done \
 && for d in $P/esp-rv32/*/; do rm -rf "$d"* ; done \
 && echo "After:" && du -sh $HOME/.arduino15 $P/* 2>/dev/null || true
USER root
RUN rm /tmp/bb.py

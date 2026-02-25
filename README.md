# IRC with Clippy

This repository packages the Docker stack you just configured: an InspIRCd server, TheLounge web client, the `clippy-bot` service backed by Ollama, and the local Ollama daemon. The bot joins `#bot` with a Clippy-inspired personality and routes prompts through `llama2:7b`.

## Contents
- `docker-compose.yml` — orchestrates InspIRCd, TheLounge, Ollama, and the Clippy bot.
- `bot/` — Python bot source plus Dockerfile/requirements (IRC client + streaming handler).
- `INSTALL.md` — step-by-step instructions for bringing up the stack locally and pushing images.
- `CHANGELOG.md` — release log for tracking changes.

## Highlights
- Clippy persona: friendly, helpful, humorous responses in `#bot`.
- Ollama `llama2:7b` model served locally, eliminating the need for remote APIs.
- Dockerized TheLounge client on port 3001 plus bare IRC ports 6667/6697.
- Persistent config via volumes (`thelounge-config`, `ollama_data`).

Refer to `INSTALL.md` for complete setup and `CHANGELOG.md` for the initial release note.

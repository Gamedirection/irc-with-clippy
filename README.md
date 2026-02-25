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

## Account login
- InspIRCd already loads the `m_account` and `m_password_hash` modules, so you can register a nick and supply a password without adding NickServ.
- From any IRC client: `/nick <nick>` then `/account register <password>` (server will store the hash).
- You can log back in with `/nick <nick>` then `/account login <password>` or set your client to use SASL with `PLAIN`/`EXTERNAL`.
  The `m_password_hash` module accepts `sha256`; run `docker compose exec irc-server mkpasswd -m sha256 <password>` to generate the hash if you need to pre-populate accounts.

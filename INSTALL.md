# Installation

1. **Install dependencies**

   - [Docker Compose](https://docs.docker.com/compose/) 2.0 or newer (bundled with Docker Desktop or available as `docker compose`).
   - Docker Engine (required for running containers).

2. **Clone or download this repository**

   ```bash
   git clone https://github.com/Gamedirection/irc-with-clippy.git
   cd irc-with-clippy
   ```

3. **Start the stack**

   ```bash
   docker compose up -d
   ```

   - InspIRCd listens on host ports `6667` (plain) and `6697` (TLS).
   - TheLounge is reachable at `http://localhost:3001`.
   - Ollama exposes `http://localhost:11435` (the container still binds to 11434).
   - Clippy joins `#bot` automatically once the IRC server is up.

4. **Interact with Clippy**

   - Open TheLounge (`http://localhost:3001`) or any IRC client and connect to `localhost:6667`.
   - Join `#bot` and trigger Clippy with `!ask <prompt>` or `@Clippy <prompt>`.

5. **Push the Clippy image (optional)**

   ```bash
   docker build -t irc-clippy-bot ./bot
   docker tag irc-clippy-bot ghcr.io/Gamedirection/irc-with-clippy/clippy-bot:latest
   docker tag irc-clippy-bot ghcr.io/Gamedirection/irc-with-clippy/clippy-bot:2026-02-25
   docker push ghcr.io/Gamedirection/irc-with-clippy/clippy-bot:latest
   docker push ghcr.io/Gamedirection/irc-with-clippy/clippy-bot:2026-02-25
   ```

   > Replace `2026-02-25` with the current date if you rebuild the image later.
   > You must have authenticated `docker login ghcr.io` with a GitHub token that has `write:packages` scope.

6. **Monitor or tear down**

   - `docker compose ps` to check status.
   - `docker compose logs clippy-bot` for bot messages.
   - `docker compose down` to stop and remove containers (volumes persist).

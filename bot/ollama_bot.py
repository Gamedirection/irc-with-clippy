#!/usr/bin/env python3
from __future__ import annotations

import json
import logging
import os
import sys
import time
from typing import Iterable, Optional

import irc.client
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

IRC_SERVER = os.environ.get("IRC_SERVER", "irc-server")
IRC_PORT = int(os.environ.get("IRC_PORT", "6667"))
BOT_NICK = os.environ.get("BOT_NICK", "Clippy")
BOT_CHANNEL = os.environ.get("BOT_CHANNEL", "#bot")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "ollama")
CONTEXT_ITEMS = max(2, int(os.environ.get("OLLAMA_CONTEXT_ITEMS", "6")))
TEMPERATURE = float(os.environ.get("OLLAMA_TEMPERATURE", "0.2"))
MAX_TOKENS = int(os.environ.get("OLLAMA_MAX_TOKENS", "512"))
SYSTEM_PROMPT = os.environ.get(
    "OLLAMA_SYSTEM_PROMPT",
    "You are Clippy the cheerful assistant. Use friendly, helpful, short sentences, add a bit of humor, and always mention tips or helpful hints while staying upbeat when responding to questions from #bot.",
)
REQUEST_TIMEOUT = float(os.environ.get("OLLAMA_TIMEOUT", "60"))


def chunk_text(text: str, limit: int = 400) -> Iterable[str]:
    text = text.replace("\r", "").strip()
    for line in text.split("\n"):
        while len(line) > limit:
            yield line[:limit]
            line = line[limit:]
        if line:
            yield line


class ConversationHistory:
    def __init__(self, max_items: int, system_prompt: str) -> None:
        self.max_items = max_items
        self.system_message = {"role": "system", "content": system_prompt}
        self.messages: list[dict[str, str]] = []

    def snapshot_with_prompt(self, prompt: str) -> list[dict[str, str]]:
        return [self.system_message] + self.messages + [{"role": "user", "content": prompt}]

    def append(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        while len(self.messages) > self.max_items:
            self.messages.pop(0)


class OllamaIRCBot(irc.client.SimpleIRCClient):
    def __init__(self) -> None:
        super().__init__()
        self.history = ConversationHistory(CONTEXT_ITEMS, SYSTEM_PROMPT)

    def on_welcome(self, connection: irc.client.ServerConnection, event: irc.client.Event) -> None:
        logging.info("Connected, joining %s", BOT_CHANNEL)
        connection.join(BOT_CHANNEL)

    def on_join(self, connection: irc.client.ServerConnection, event: irc.client.Event) -> None:
        if event.source.nick == BOT_NICK and event.target.lower() == BOT_CHANNEL.lower():
            connection.privmsg(
                BOT_CHANNEL,
                f"{BOT_NICK} is listening. Use '!ask <question>' or '@{BOT_NICK} <question>' and maybe ask for a tip.",
            )

    def on_pubmsg(self, connection: irc.client.ServerConnection, event: irc.client.Event) -> None:
        if event.source.nick == BOT_NICK:
            return
        if event.target.lower() != BOT_CHANNEL.lower():
            return
        prompt = self.extract_prompt(event.arguments[0])
        if not prompt:
            return
        connection.privmsg(BOT_CHANNEL, f"{BOT_NICK} is thinking… What can I help with next?")
        response = self.query_ollama(prompt)
        if response:
            for chunk in chunk_text(response):
                connection.privmsg(BOT_CHANNEL, chunk)

    def extract_prompt(self, text: str) -> Optional[str]:
        trimmed = text.strip()
        lower = trimmed.lower()
        triggers = [
            "!ask ",
            "!ollama ",
            f"{BOT_NICK.lower()}: ",
            f"{BOT_NICK.lower()}, ",
            f"{BOT_NICK.lower()} ",
        ]
        for trigger in triggers:
            if lower.startswith(trigger):
                return trimmed[len(trigger):].strip()
        mention = f"@{BOT_NICK.lower()}"
        if mention in lower:
            offset = lower.index(mention) + len(mention)
            remainder = trimmed[offset:].strip(" ,:;\t")
            return remainder or trimmed
        return None

    def query_ollama(self, prompt: str) -> Optional[str]:
        payload = {
            "messages": self.history.snapshot_with_prompt(prompt),
            "temperature": TEMPERATURE,
            "max_tokens": MAX_TOKENS,
        }
        try:
            payload["model"] = OLLAMA_MODEL
            resp = requests.post(
                f"{OLLAMA_URL.rstrip('/')}/api/chat",
                json=payload,
                timeout=REQUEST_TIMEOUT,
            )
            stream_text = []
            with resp:
                resp.raise_for_status()
                for raw in resp.iter_lines(decode_unicode=True):
                    if not raw:
                        continue
                    try:
                        chunk = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    message = chunk.get("message", {}).get("content", "")
                    if message:
                        stream_text.append(message)
                    if chunk.get("done") or chunk.get("done_reason"):
                        break
            combined = "".join(stream_text).strip()
            if not combined:
                raise ValueError("empty reply from Ollama")
            self.history.append("user", prompt)
            self.history.append("assistant", combined)
            return combined
        except Exception as err:  # pylint: disable=broad-except
            logging.exception("Failed to query Ollama: %s", err)
            return f"Error: {err}"


def main() -> None:
    bot = OllamaIRCBot()
    while True:
        try:
            logging.info("Connecting to %s:%s as %s", IRC_SERVER, IRC_PORT, BOT_NICK)
            bot.connect(IRC_SERVER, IRC_PORT, BOT_NICK)
            bot.start()
        except KeyboardInterrupt:
            logging.info("Interrupted, shutting down.")
            bot.disconnect("shutting down")
            sys.exit(0)
        except irc.client.ServerConnectionError as err:
            logging.warning("Connection error, retrying: %s", err)
            time.sleep(5)
        except Exception as err:  # pylint: disable=broad-except
            logging.exception("Unexpected error: %s", err)
            time.sleep(5)


if __name__ == "__main__":
    main()

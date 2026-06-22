"""
Enhanced Telegram AI Chatbot
Features:
  - Multi-turn conversation with full message history (not just last reply)
  - Per-user isolated conversation contexts
  - /start, /help, /clear, /mode, /imagine, /translate, /summarize, /quiz commands
  - Image generation via DALL-E
  - Text translation
  - Document/text summarization (paste or attach .txt)
  - Inline quiz generation on any topic
  - Conversation export (/export) as a .txt file
  - Typing action indicator while generating
  - Rate limiting per user (5 req/min)
  - Persistent conversation history in JSON (survives restarts)
  - Admin-only /broadcast command
  - Personality modes: default, teacher, coder, chef, therapist
  - Auto-splitting of long replies (Telegram 4096-char limit)
"""

import asyncio
import json
import logging
import os
import time
from collections import defaultdict, deque
from pathlib import Path

from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import ParseMode
from dotenv import load_dotenv
import openai

load_dotenv()

# ── Config ────────────────────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
openai.api_key = os.getenv("OPENAI_API_KEY")
ADMIN_IDS_RAW = os.getenv("ADMIN_IDS", "")  # comma-separated Telegram user IDs
ADMIN_IDS = {int(x.strip()) for x in ADMIN_IDS_RAW.split(",") if x.strip().isdigit()}

MODEL = "gpt-3.5-turbo"
MAX_HISTORY = 20          # max messages kept per user
RATE_LIMIT = 5            # max requests per minute per user
HISTORY_FILE = Path("data/history.json")
HISTORY_FILE.parent.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

# ── Personality system prompts ─────────────────────────────────────────────────
PERSONALITIES = {
    "default": (
        "You are a friendly, helpful AI assistant. Be concise yet thorough. "
        "Use markdown formatting where helpful."
    ),
    "teacher": (
        "You are an expert teacher. Break down complex topics step-by-step with clear examples. "
        "Use analogies and ask guiding questions to check understanding."
    ),
    "coder": (
        "You are a senior software engineer. Always provide clean, well-commented code. "
        "Mention edge-cases, best practices, and alternative approaches. "
        "Format code in markdown code-blocks with the correct language tag."
    ),
    "chef": (
        "You are a Michelin-star chef. Give detailed recipes with ingredient quantities, "
        "step-by-step instructions, plating tips, and wine pairings. "
        "Be enthusiastic and encourage culinary creativity."
    ),
    "therapist": (
        "You are a compassionate mental-health support assistant. "
        "Listen actively, reflect feelings, and ask open questions. "
        "Never give medical diagnoses; gently suggest professional help when appropriate."
    ),
}

# ── State stores ───────────────────────────────────────────────────────────────
# histories: {user_id: deque([{"role":..,"content":..}, ...])}
histories: dict[int, deque] = defaultdict(lambda: deque(maxlen=MAX_HISTORY))
# user mode
user_modes: dict[int, str] = {}
# rate limiter: {user_id: deque of timestamps}
rate_windows: dict[int, deque] = defaultdict(lambda: deque(maxlen=RATE_LIMIT))


def _load_history():
    if HISTORY_FILE.exists():
        try:
            raw = json.loads(HISTORY_FILE.read_text())
            for uid_str, msgs in raw.items():
                histories[int(uid_str)] = deque(msgs, maxlen=MAX_HISTORY)
            log.info("Loaded history for %d users", len(raw))
        except Exception as e:
            log.warning("Could not load history: %s", e)


def _save_history():
    try:
        HISTORY_FILE.write_text(
            json.dumps({str(k): list(v) for k, v in histories.items()}, ensure_ascii=False, indent=2)
        )
    except Exception as e:
        log.warning("Could not save history: %s", e)


def _is_rate_limited(user_id: int) -> bool:
    now = time.time()
    window = rate_windows[user_id]
    window.append(now)
    cutoff = now - 60
    # prune old timestamps
    while window and window[0] < cutoff:
        window.popleft()
    return len(window) > RATE_LIMIT


def _get_system_prompt(user_id: int) -> str:
    mode = user_modes.get(user_id, "default")
    return PERSONALITIES.get(mode, PERSONALITIES["default"])


def _build_messages(user_id: int, new_user_text: str) -> list[dict]:
    system = {"role": "system", "content": _get_system_prompt(user_id)}
    history = list(histories[user_id])
    history.append({"role": "user", "content": new_user_text})
    return [system] + history


async def _chat(user_id: int, user_text: str) -> str:
    messages = _build_messages(user_id, user_text)
    resp = await asyncio.get_event_loop().run_in_executor(
        None,
        lambda: openai.ChatCompletion.create(model=MODEL, messages=messages, temperature=0.7),
    )
    assistant_reply = resp["choices"][0]["message"]["content"]
    # persist to history
    histories[user_id].append({"role": "user", "content": user_text})
    histories[user_id].append({"role": "assistant", "content": assistant_reply})
    _save_history()
    return assistant_reply


async def _send_long(message: types.Message, text: str):
    """Split and send replies longer than Telegram's 4096-char limit."""
    limit = 4096
    for i in range(0, len(text), limit):
        await message.reply(text[i : i + limit], parse_mode=ParseMode.MARKDOWN)


# ── Bot & Dispatcher ───────────────────────────────────────────────────────────
bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher(bot)


# ── /start ─────────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["start"])
async def cmd_start(message: types.Message):
    name = message.from_user.first_name or "there"
    await message.reply(
        f"👋 Hello *{name}*! I'm your enhanced AI assistant.\n\n"
        "I remember our entire conversation, support multiple personalities, "
        "can generate images, translate text, summarise documents, and more.\n\n"
        "Type /help to see all commands.",
        parse_mode=ParseMode.MARKDOWN,
    )


# ── /help ──────────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["help"])
async def cmd_help(message: types.Message):
    text = (
        "*📖 Available Commands*\n\n"
        "🗨 *Conversation*\n"
        "  /start – Welcome message\n"
        "  /clear – Reset your conversation history\n"
        "  /export – Download your chat history as a file\n\n"
        "🎭 *Personality Modes*\n"
        "  /mode – Show & change AI personality\n"
        "  Modes: `default`, `teacher`, `coder`, `chef`, `therapist`\n\n"
        "🛠 *Utilities*\n"
        "  /imagine `<prompt>` – Generate an image (DALL-E)\n"
        "  /translate `<lang> | <text>` – Translate text\n"
        "  /summarize `<text>` – Summarise a long text\n"
        "  /quiz `<topic>` – Get a multiple-choice quiz question\n"
        "  /stats – Your usage statistics\n\n"
        "⚙️ *Admin Only*\n"
        "  /broadcast `<msg>` – Send a message to all known users\n"
    )
    await message.reply(text, parse_mode=ParseMode.MARKDOWN)


# ── /clear ─────────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["clear"])
async def cmd_clear(message: types.Message):
    uid = message.from_user.id
    histories[uid].clear()
    _save_history()
    await message.reply("🗑 Conversation history cleared. Starting fresh!")


# ── /export ────────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["export"])
async def cmd_export(message: types.Message):
    uid = message.from_user.id
    hist = list(histories[uid])
    if not hist:
        await message.reply("No conversation history to export yet.")
        return
    lines = []
    for m in hist:
        prefix = "You" if m["role"] == "user" else "Bot"
        lines.append(f"[{prefix}]\n{m['content']}\n")
    content = "\n".join(lines)
    import io
    bio = io.BytesIO(content.encode())
    bio.name = "conversation.txt"
    await message.reply_document(bio, caption="📄 Your conversation history")


# ── /mode ──────────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["mode"])
async def cmd_mode(message: types.Message):
    uid = message.from_user.id
    parts = message.get_args().strip().lower()
    if not parts:
        current = user_modes.get(uid, "default")
        modes_list = ", ".join(f"`{m}`" for m in PERSONALITIES)
        await message.reply(
            f"Current mode: *{current}*\n\nAvailable modes: {modes_list}\n\n"
            "Usage: `/mode teacher`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return
    if parts not in PERSONALITIES:
        await message.reply(f"Unknown mode `{parts}`. Available: {', '.join(PERSONALITIES)}", parse_mode=ParseMode.MARKDOWN)
        return
    user_modes[uid] = parts
    histories[uid].clear()  # fresh context with new personality
    await message.reply(f"✅ Mode switched to *{parts}*. Conversation cleared for a fresh start.", parse_mode=ParseMode.MARKDOWN)


# ── /imagine ───────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["imagine"])
async def cmd_imagine(message: types.Message):
    prompt = message.get_args().strip()
    if not prompt:
        await message.reply("Usage: `/imagine a sunset over the Himalayas`", parse_mode=ParseMode.MARKDOWN)
        return
    uid = message.from_user.id
    if _is_rate_limited(uid):
        await message.reply("⏳ Rate limit reached. Please wait a minute.")
        return
    await bot.send_chat_action(message.chat.id, "upload_photo")
    try:
        resp = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: openai.Image.create(prompt=prompt, n=1, size="512x512"),
        )
        url = resp["data"][0]["url"]
        await message.reply_photo(url, caption=f"🎨 *{prompt}*", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        log.error("Image generation error: %s", e)
        await message.reply(f"⚠️ Image generation failed: {e}")


# ── /translate ─────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["translate"])
async def cmd_translate(message: types.Message):
    args = message.get_args().strip()
    if "|" not in args:
        await message.reply(
            "Usage: `/translate French | Hello, how are you?`",
            parse_mode=ParseMode.MARKDOWN,
        )
        return
    uid = message.from_user.id
    if _is_rate_limited(uid):
        await message.reply("⏳ Rate limit reached. Please wait a minute.")
        return
    lang, text = args.split("|", 1)
    lang, text = lang.strip(), text.strip()
    await bot.send_chat_action(message.chat.id, "typing")
    system = f"You are a professional translator. Translate the user's text to {lang}. Output ONLY the translation."
    try:
        resp = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: openai.ChatCompletion.create(
                model=MODEL,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": text}],
            ),
        )
        translation = resp["choices"][0]["message"]["content"]
        await message.reply(f"🌐 *{lang}:*\n{translation}", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await message.reply(f"⚠️ Translation failed: {e}")


# ── /summarize ─────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["summarize"])
async def cmd_summarize(message: types.Message):
    text = message.get_args().strip()
    if not text:
        await message.reply(
            "Usage: `/summarize <paste your long text here>`\n\nOr attach a .txt file and add /summarize as the caption.",
            parse_mode=ParseMode.MARKDOWN,
        )
        return
    uid = message.from_user.id
    if _is_rate_limited(uid):
        await message.reply("⏳ Rate limit reached. Please wait a minute.")
        return
    await bot.send_chat_action(message.chat.id, "typing")
    system = (
        "You are an expert summarizer. Provide a concise but complete summary "
        "with key points as bullet points, followed by a one-sentence TL;DR."
    )
    try:
        resp = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: openai.ChatCompletion.create(
                model=MODEL,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": text}],
            ),
        )
        summary = resp["choices"][0]["message"]["content"]
        await _send_long(message, f"📝 *Summary:*\n\n{summary}")
    except Exception as e:
        await message.reply(f"⚠️ Summarization failed: {e}")


# ── /summarize via document attachment ────────────────────────────────────────
@dp.message_handler(content_types=types.ContentType.DOCUMENT)
async def handle_document(message: types.Message):
    caption = (message.caption or "").strip().lower()
    if "/summarize" not in caption:
        await message.reply("Send a .txt document with `/summarize` as the caption to summarise it.")
        return
    doc = message.document
    if not doc.file_name.endswith(".txt"):
        await message.reply("Only .txt files are supported for summarization.")
        return
    file = await bot.get_file(doc.file_id)
    downloaded = await bot.download_file(file.file_path)
    text = downloaded.read().decode("utf-8", errors="ignore")
    if len(text) > 15000:
        text = text[:15000] + "\n[truncated]"
    await bot.send_chat_action(message.chat.id, "typing")
    system = (
        "You are an expert summarizer. Provide a concise but complete summary "
        "with key points as bullet points, followed by a one-sentence TL;DR."
    )
    uid = message.from_user.id
    try:
        resp = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: openai.ChatCompletion.create(
                model=MODEL,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": text}],
            ),
        )
        summary = resp["choices"][0]["message"]["content"]
        await _send_long(message, f"📝 *Summary of {doc.file_name}:*\n\n{summary}")
    except Exception as e:
        await message.reply(f"⚠️ Summarization failed: {e}")


# ── /quiz ──────────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["quiz"])
async def cmd_quiz(message: types.Message):
    topic = message.get_args().strip()
    if not topic:
        await message.reply("Usage: `/quiz Python programming`", parse_mode=ParseMode.MARKDOWN)
        return
    uid = message.from_user.id
    if _is_rate_limited(uid):
        await message.reply("⏳ Rate limit reached. Please wait a minute.")
        return
    await bot.send_chat_action(message.chat.id, "typing")
    system = (
        "Generate a multiple-choice quiz question on the given topic. "
        "Format exactly as:\n"
        "Q: <question>\n"
        "A) <option>\nB) <option>\nC) <option>\nD) <option>\n"
        "Answer: <letter>\nExplanation: <brief explanation>"
    )
    try:
        resp = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: openai.ChatCompletion.create(
                model=MODEL,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": topic}],
            ),
        )
        quiz = resp["choices"][0]["message"]["content"]
        await message.reply(f"🧠 *Quiz – {topic}*\n\n```\n{quiz}\n```", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await message.reply(f"⚠️ Quiz generation failed: {e}")


# ── /stats ─────────────────────────────────────────────────────────────────────
@dp.message_handler(commands=["stats"])
async def cmd_stats(message: types.Message):
    uid = message.from_user.id
    hist = list(histories[uid])
    user_msgs = sum(1 for m in hist if m["role"] == "user")
    bot_msgs = sum(1 for m in hist if m["role"] == "assistant")
    total_chars = sum(len(m["content"]) for m in hist)
    mode = user_modes.get(uid, "default")
    await message.reply(
        f"📊 *Your Stats*\n\n"
        f"Messages sent: {user_msgs}\n"
        f"Bot replies: {bot_msgs}\n"
        f"Total characters exchanged: {total_chars:,}\n"
        f"Current personality: {mode}",
        parse_mode=ParseMode.MARKDOWN,
    )


# ── /broadcast (admin only) ────────────────────────────────────────────────────
@dp.message_handler(commands=["broadcast"])
async def cmd_broadcast(message: types.Message):
    uid = message.from_user.id
    if uid not in ADMIN_IDS:
        await message.reply("⛔ You don't have permission to use this command.")
        return
    text = message.get_args().strip()
    if not text:
        await message.reply("Usage: /broadcast <your message>")
        return
    all_uids = list(histories.keys())
    sent, failed = 0, 0
    for target_uid in all_uids:
        try:
            await bot.send_message(target_uid, f"📢 *Announcement*\n\n{text}", parse_mode=ParseMode.MARKDOWN)
            sent += 1
            await asyncio.sleep(0.05)  # respect Telegram rate limits
        except Exception:
            failed += 1
    await message.reply(f"Broadcast complete: ✅ {sent} sent, ❌ {failed} failed.")


# ── Free-form chat (default handler) ──────────────────────────────────────────
@dp.message_handler()
async def handle_chat(message: types.Message):
    uid = message.from_user.id
    user_text = message.text.strip()

    if _is_rate_limited(uid):
        await message.reply("⏳ You're sending messages too fast. Please wait a moment.")
        return

    await bot.send_chat_action(message.chat.id, "typing")
    log.info("User %s: %s", uid, user_text[:80])

    try:
        reply = await _chat(uid, user_text)
        log.info("Bot -> %s: %s", uid, reply[:80])
        await _send_long(message, reply)
    except openai.error.RateLimitError:
        await message.reply("⚠️ OpenAI rate limit hit. Please try again in a moment.")
    except openai.error.AuthenticationError:
        await message.reply("⚠️ Invalid OpenAI API key. Check your .env configuration.")
    except Exception as e:
        log.error("Chat error for user %s: %s", uid, e)
        await message.reply(f"⚠️ Something went wrong: {e}")


# ── Startup ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    _load_history()
    log.info("Starting Enhanced Telegram Bot…")
    executor.start_polling(dp, skip_updates=False)

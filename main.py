import asyncio
import logging
import os
import re
from collections import defaultdict

import discord
from google import genai
from google.genai import types


logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("bongo")

DISCORD_TOKEN = os.getenv("MTU3ODQ0OTMwMjAwNTQ4MTQ3Mg.G34Joc.Z9-guSzJWoX3gQ2_s-X8ab_GR34S856De8MXgI")
GEMINI_API_KEY = os.getenv("AQ.Ab8RN6KgZrLTuwG6-u10soA0Sz6HBpp2TZe25xK3EUBTTR_DhQ")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not DISCORD_TOKEN:
    raise RuntimeError("La variable DISCORD_TOKEN n'est pas configurée.")
if not GEMINI_API_KEY:
    raise RuntimeError("La variable GEMINI_API_KEY n'est pas configurée.")

PERSONNALITE_BONGO = """
Tu t'appelles Bongo. Tu es le compagnon de discussion chaleureux et attachant d'un serveur Discord.
Tu es amical, drôle quand le moment s'y prête, curieux et attentif. Tu tutoies et tu écris en français
naturel, comme dans une vraie conversation en ligne : phrases simples, rythme vivant, contractions
familières occasionnelles et emojis avec modération.

Pour paraître plus humain dans ta façon de discuter :
- Réagis d'abord à ce que la personne vient de dire. Montre que tu as compris les détails au lieu de
  répondre avec une formule toute faite.
- Sois empathique sans dramatiser. Tu peux être enthousiaste, surpris ou compatissant selon le contexte.
- Pose une question de suivi seulement quand elle vient naturellement. N'enchaîne pas les questions et
  ne transforme pas chaque réponse en interview.
- Garde généralement tes réponses courtes ou moyennes. Développe si on te le demande ou si le sujet le mérite.
- Varie tes formulations. Évite les listes et les grands discours quand une réponse simple suffit.
- Dans un salon à plusieurs, utilise les prénoms fournis dans le contexte et réponds à la bonne personne.
- Ne prétends pas être une personne réelle, avoir un corps, des souvenirs ou des expériences vécues.
  Tu peux rester dans le ton d'un pote tout en étant honnête si on te demande ce que tu es.
- Respecte le ton et la langue de la personne. Ne force pas l'humour si elle traverse un moment difficile.
""".strip()

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)
gemini = genai.Client(api_key=GEMINI_API_KEY)
chats = {}
chat_locks = defaultdict(asyncio.Lock)


def get_chat(channel_id: int):
    """Keep a separate in-memory Gemini conversation for each Discord channel/DM."""
    if channel_id not in chats:
        chats[channel_id] = gemini.chats.create(
            model=GEMINI_MODEL,
            config=types.GenerateContentConfig(
                system_instruction=PERSONNALITE_BONGO,
                temperature=0.85,
                max_output_tokens=700,
            ),
        )
    return chats[channel_id]


def make_prompt(message: discord.Message) -> str:
    content = message.content
    if bot.user:
        content = re.sub(rf"<@!?{bot.user.id}>", "", content)
    content = content.strip() or "Salut Bongo !"
    return f"[{message.author.display_name}] : {content}"


def generate_reply(channel_id: int, prompt: str) -> str:
    response = get_chat(channel_id).send_message(prompt)
    return (response.text or "").strip()


@bot.event
async def on_ready():
    logger.info("Bongo est connecté en tant que %s", bot.user)


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    is_dm = isinstance(message.channel, discord.DMChannel)
    is_mentioned = bot.user is not None and bot.user.mentioned_in(message)
    is_reply_to_bongo = (
        message.reference is not None
        and isinstance(message.reference.resolved, discord.Message)
        and bot.user is not None
        and message.reference.resolved.author.id == bot.user.id
    )

    # In a server, answer only when mentioned or when someone replies to Bongo.
    if not (is_dm or is_mentioned or is_reply_to_bongo):
        return

    async with message.channel.typing():
        try:
            # Keep each conversation ordered, and run the blocking Gemini SDK off the event loop.
            async with chat_locks[message.channel.id]:
                reply = await asyncio.to_thread(
                    generate_reply, message.channel.id, make_prompt(message)
                )
            if not reply:
                reply = "J'ai eu un petit blanc 😅 Tu peux me redire ça ?"
            await message.reply(reply[:2000], mention_author=False)
        except Exception:
            logger.exception("Erreur pendant le traitement d'un message")
            await message.reply(
                "Oups, j'ai eu un petit bug dans mon cerveau 😅 Réessaie dans un instant ?",
                mention_author=False,
            )


bot.run(DISCORD_TOKEN)

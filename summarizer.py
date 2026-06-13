from groq import AsyncGroq
from config import GROQ_API_KEY


def _get_client():
    return AsyncGroq(api_key=GROQ_API_KEY)


async def summarize_sport(sport: str, articles: list[dict]) -> str:
    if not articles:
        return ""

    titles_brief = []
    for a in articles[:10]:
        line = f"- {a['title']}"
        if a["summary"]:
            line += f": {a['summary'][:200]}"
        titles_brief.append(line)

    articles_text = "\n".join(titles_brief)

    prompt = f"""Ты — спортивный журналист. Напиши краткое саммари последних новостей по {sport}.

Новости за последние часы:
{articles_text}

ВАЖНО: Пиши ТОЛЬКО обычный текст. Никакой разметки, никаких ##, **, `-` и прочего.

Формат ответа:
Напиши 3-7 пунктов. Каждый пункт начинай с короткого заголовка через двоеточие (например "Футбол, АПЛ: ..."). После заголовка — 1-2 предложения сути.

В конце отдельной строкой напиши "Итого:" и одним предложением общую тенденцию.

Пиши на русском языке. Эмодзи допускай умеренно (1-2 на весь блок)."""

    client = _get_client()
    response = await client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800,
        temperature=0.7,
    )

    return response.choices[0].message.content.strip()


def _format_summary(raw: str, sport: str) -> str:
    lines = raw.split("\n")
    formatted = []

    emoji_map = {
        "Футбол": "⚽",
        "Хоккей": "🏒",
        "Баскетбол": "🏀",
        "Теннис": "🎾",
        "MMA / Бокс": "🥊",
        "Формула-1": "🏎",
        "Моторспорт": "🏎",
        "Регби": "🏉",
        "Гольф": "⛳",
    }
    emoji = emoji_map.get(sport, "🏆")

    formatted.append(f"{emoji} <b>{sport}</b>")
    formatted.append("")

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith("Итого"):
            formatted.append("")
            formatted.append(f"💡 <i>{line}</i>")
        elif ":" in line and len(line) < 200:
            title, body = line.split(":", 1)
            formatted.append(f"▸ <b>{title.strip()}</b>:{body.strip()}")
        else:
            formatted.append(f"  {line}")

    return "\n".join(formatted)


async def generate_full_summary(all_news: dict[str, list[dict]]) -> list[str]:
    if not all_news:
        return ["Нет свежих спортивных новостей за последние часы."]

    messages = []

    header = "╔══════════════════════╗\n"
    header += "   🏆  <b>СПОРТИВНОЕ САММАРИ</b>\n"
    header += "╚══════════════════════╝"
    messages.append(header)

    for sport, articles in all_news.items():
        raw = await summarize_sport(sport, articles)
        if raw:
            messages.append(_format_summary(raw, sport))

    messages.append("─" * 22 + "\n🤖 <i>автоматическая сводка</i>")

    return messages

import html
import logging

from aiogram import Router, types
from aiogram.filters import Command

from application.country_service import CountryService
from domain.country import Country
from domain.exceptions import APIUnavailableError, CountryNotFoundError
from infrastructure.sqlite_storage import UserSettingsStorage

logger = logging.getLogger(__name__)
router = Router()


def _fmt_int(n: float) -> str:
    """Число с разделителями разрядов и пробелами (1 234 567)."""
    return f"{int(n):,}".replace(",", " ")


def _format_country(country: Country) -> str:
    lines = [
        f"🌍 <b>{html.escape(country.name)}</b>",
        f"🏛 Столица: {html.escape(country.capital)}",
        f"👥 Население: {_fmt_int(country.population)}",
        f"📐 Площадь: {_fmt_int(country.area)} км²",
        f"🌐 Регион: {html.escape(country.region)}",
    ]
    if country.currency:
        lines.append(f"💰 Валюта: {html.escape(country.currency)}")
    if country.languages:
        langs = ", ".join(html.escape(lang) for lang in country.languages)
        lines.append(f"🗣 Языки: {langs}")
    return "\n".join(lines)


@router.message(Command("start"))
async def cmd_start(message: types.Message) -> None:
    await message.answer(
        "👋 Привет! Я справочник по странам.\n\n"
        "Команды:\n"
        "/country &lt;название&gt; — информация о стране\n"
        "/region &lt;регион&gt; — страны региона (Africa, Americas, Asia, Europe, Oceania, Antarctic)\n"
        "/compare &lt;страна1&gt;, &lt;страна2&gt; — сравнить две страны (через запятую)\n"
        "/save &lt;название&gt; — сохранить страну в избранное\n"
        "/favorites — показать избранное\n"
        "/help — помощь",
        parse_mode="HTML",
    )


@router.message(Command("help"))
async def cmd_help(message: types.Message) -> None:
    await cmd_start(message)


@router.message(Command("country"))
async def cmd_country(message: types.Message, service: CountryService) -> None:
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer(
            "Укажите название страны: /country &lt;название&gt;",
            parse_mode="HTML",
        )
        return
    try:
        country = await service.get_country_info(args[1])
        text = _format_country(country)
        if country.flag_url:
            try:
                await message.answer_photo(
                    country.flag_url, caption=text, parse_mode="HTML"
                )
                return
            except Exception as exc:
                logger.warning("Не удалось отправить флаг: %s", exc)
        await message.answer(text, parse_mode="HTML")
    except ValueError as exc:
        await message.answer(f"⚠️ {exc}")
    except CountryNotFoundError as exc:
        await message.answer(f"🔍 {exc}")
    except APIUnavailableError as exc:
        await message.answer(f"⏳ {exc}")
    except Exception:
        logger.exception("Неожиданная ошибка в /country")
        await message.answer("❌ Произошла непредвиденная ошибка.")


@router.message(Command("region"))
async def cmd_region(message: types.Message, service: CountryService) -> None:
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer(
            "Укажите регион: /region &lt;регион&gt;\n"
            "Доступные: Africa, Americas, Asia, Europe, Oceania, Antarctic",
            parse_mode="HTML",
        )
        return
    try:
        countries = await service.get_region_countries(args[1])
        if not countries:
            await message.answer("В этом регионе нет стран.")
            return
        header = (
            f"🌐 <b>{html.escape(args[1].capitalize())}</b> — "
            f"{len(countries)} стран(ы):"
        )
        lines = [header]
        for country in countries:
            lines.append(f"• {html.escape(country.name)} — {html.escape(country.capital)}")
        text = "\n".join(lines)
        if len(text) > 4000:
            text = text[:4000] + "\n… (список обрезан)"
        await message.answer(text, parse_mode="HTML")
    except ValueError as exc:
        await message.answer(f"⚠️ {exc}")
    except APIUnavailableError as exc:
        await message.answer(f"⏳ {exc}")
    except Exception:
        logger.exception("Неожиданная ошибка в /region")
        await message.answer("❌ Произошла непредвиденная ошибка.")


@router.message(Command("compare"))
async def cmd_compare(message: types.Message, service: CountryService) -> None:
    args = message.text.split(maxsplit=1)
    if len(args) < 2 or "," not in args[1]:
        await message.answer(
            "Укажите две страны через запятую: "
            "/compare &lt;страна1&gt;, &lt;страна2&gt;\n"
            "Например: /compare United States, Japan",
            parse_mode="HTML",
        )
        return
    parts = [p.strip() for p in args[1].split(",", 1)]
    if len(parts) != 2 or not all(parts):
        await message.answer("Нужно ровно две страны через запятую.")
        return
    name1, name2 = parts
    try:
        c1, c2 = await service.compare_countries(name1, name2)
        text = (
            "⚖️ <b>Сравнение</b>\n\n"
            f"🌍 <b>{html.escape(c1.name)}</b>\n"
            f"👥 Население: {_fmt_int(c1.population)}\n"
            f"📐 Площадь: {_fmt_int(c1.area)} км²\n\n"
            f"🌍 <b>{html.escape(c2.name)}</b>\n"
            f"👥 Население: {_fmt_int(c2.population)}\n"
            f"📐 Площадь: {_fmt_int(c2.area)} км²"
        )
        await message.answer(text, parse_mode="HTML")
    except ValueError as exc:
        await message.answer(f"⚠️ {exc}")
    except CountryNotFoundError as exc:
        await message.answer(f"🔍 {exc}")
    except APIUnavailableError as exc:
        await message.answer(f"⏳ {exc}")
    except Exception:
        logger.exception("Неожиданная ошибка в /compare")
        await message.answer("❌ Произошла непредвиденная ошибка.")


@router.message(Command("save"))
async def cmd_save(
    message: types.Message,
    service: CountryService,
    settings: UserSettingsStorage,
) -> None:
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer(
            "Укажите страну: /save &lt;название&gt;", parse_mode="HTML"
        )
        return
    try:
        country = await service.get_country_info(args[1])
        settings.save_favorite(message.from_user.id, country.name)
        await message.answer(
            f"⭐ {html.escape(country.name)} сохранена в избранное.",
            parse_mode="HTML",
        )
    except ValueError as exc:
        await message.answer(f"⚠️ {exc}")
    except CountryNotFoundError as exc:
        await message.answer(f"🔍 {exc}")
    except APIUnavailableError as exc:
        await message.answer(f"⏳ {exc}")


@router.message(Command("favorites"))
async def cmd_favorites(
    message: types.Message,
    settings: UserSettingsStorage,
) -> None:
    favorite = settings.get_favorite(message.from_user.id)
    if favorite:
        await message.answer(
            f"⭐ Ваша избранная страна: {html.escape(favorite)}",
            parse_mode="HTML",
        )
    else:
        await message.answer(
            "У вас пока нет избранных стран. Используйте /save &lt;страна&gt;",
            parse_mode="HTML",
        )


@router.message()
async def fallback(message: types.Message) -> None:
    await message.answer(
        "Не понимаю. Используйте /help, чтобы увидеть список команд."
    )

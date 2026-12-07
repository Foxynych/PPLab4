from aiogram import Router, types
from aiogram.filters import Command
from application.country_service import CountryService
from domain.exceptions import CountryNotFoundError, APIUnavailableError

router = Router()

@router.message(Command("country"))
async def cmd_country(message: types.Message, service: CountryService):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Укажите название страны: /country <название>")
        return

    try:
        country = await service.get_country_info(args[1])
        text = (
            f"🌍 **{country.name}**\n"
            f"🏛 Столица: {country.capital}\n"
            f"👥 Население: {country.population:,}\n"
            f"📐 Площадь: {country.area:,} км²\n"
            f"🌐 Регион: {country.region}"
        )
        if country.flag_url:
            await message.answer_photo(country.flag_url, caption=text, parse_mode="Markdown")
        else:
            await message.answer(text, parse_mode="Markdown")
    except ValueError as e:
        await message.answer(f"⚠️ {e}")
    except CountryNotFoundError as e:
        await message.answer(f"🔍 {e}")
    except APIUnavailableError as e:
        await message.answer(f"⏳ {e}")
from aiogram import Bot


async def notify_admin(bot: Bot, data: dict, lead_id: int):
    from handlers.admin.lead import get_lead_manage_kb
    from config import ADMIN_ID
    clean_phone = data['client_phone'].replace(" ", "").replace("-", "")
    category_id = data.get('category_id')

    comment = data.get('comment')
    comment_display = comment if comment and comment != '-' else 'Нет'

    text = (
        f"🔔 **НОВАЯ ЗАЯВКА №{lead_id}**\n\n"
        f"📦 Товар: {data.get('product_name', 'Не указан')}\n"
        f"👤 Клиент: [{data['client_name']}](tg://user?id={data['user_id']})\n"
        f"📞 Телефон: [{data['client_phone']}](tel:{clean_phone})\n"
        f"💬 Вопрос: {comment_display}\n"
        f"🆔 ID клиента: `{data['user_id']}`"
    )

    await bot.send_message(
        chat_id=ADMIN_ID,
        text=text,
        reply_markup=get_lead_manage_kb(lead_id, data['user_id'], category_id),
        parse_mode="Markdown"
    )
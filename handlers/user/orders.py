from utils.logger import log_error
import re
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

import crud
from utils.states import ContactStates
from utils.notifications import notify_admin
from utils.helpers import delete_messages, safe_edit_text
from keyboards.inline import main_menu_keyboard, get_form_nav_kb
from config import MANAGER_USERNAME

router = Router()

PHONE_PATTERN = r"^\+?[78][-\s]?\(?\d{3}\)?[-\s]?\d{3}[-\s]?\d{2}[-\s]?\d{2}$"

async def add_msg_ids(state: FSMContext, *new_ids: int):
	"""Вспомогательная функция для добавления ID сообщений в состояние без дубликатов"""
	data = await state.get_data()
	msg_ids = data.get("msg_ids", [])
	for mid in new_ids:
		if mid and mid not in msg_ids:
			msg_ids.append(mid)
	await state.update_data(msg_ids=msg_ids)
	return msg_ids


@router.callback_query(F.data == "ask_question")
async def ask_question_redirect(cb: CallbackQuery):
	url = f"https://t.me/{MANAGER_USERNAME.lstrip('@')}"
	await cb.message.answer(f"❓ Для связи с менеджером: {url}")
	await cb.answer()

@router.callback_query(F.data.startswith(("consult", "get_consult", "order_")))
async def start_form_process(cb: CallbackQuery, state: FSMContext):
	"""Единая точка входа для консультаций и заказов"""
	await state.clear()

	# Определяем тип действия
	# Определяем тип действия и ID товара
	action = "order" if cb.data.startswith("order_") else "consult"
	product_id = None

	data_parts = cb.data.split("_")
	if len(data_parts) > 1 and data_parts[1].isdigit():
		product_id = int(data_parts[1])

	product = await crud.get_product_by_id(product_id) if product_id else None
	product_name = product.name if product else "Общая консультация"

	# Сохраняем данные для возврата
	p_idx = 0  # По умолчанию к первому товару категории
	cat_id = product.category_id if product else None

	await state.update_data(
		action=action,
		product_id=product_id,
		product_name=product_name,
		category_id=cat_id,
		p_idx=p_idx
	)
	# Инициализируем список с ID карточки (чтобы ее тоже почистить если она стала формой)
	await state.update_data(msg_ids=[cb.message.message_id])

	await state.set_state(ContactStates.waiting_for_name)
	text = f"🛒 *Оформление заказа*\n📦 Товар: {product_name}\n\n" if action == "order" else ""
	prompt_text = f"{text}👤 Введите ваше имя:"
	
	# Первая кнопка "Назад" ведет к товару
	back_data = f"page_{cat_id}_{p_idx}" if cat_id is not None else "main"
	msg = await safe_edit_text(cb, prompt_text, reply_markup=get_form_nav_kb(back_data), parse_mode="Markdown")
	
	# Добавляем ID сообщения с формой (если оно новое)
	if msg:
		await add_msg_ids(state, msg.message_id)
	
	await cb.answer()


@router.callback_query(F.data.startswith("form_back_"))
async def process_form_back(cb: CallbackQuery, state: FSMContext):
	"""Обработка возврата к предыдущему шагу формы"""
	data = await state.get_data()
	step = cb.data.split("_")[-1]
	
	if step == "name":
		await state.set_state(ContactStates.waiting_for_name)
		product_name = data.get("product_name", "Услуга")
		action = data.get("action")
		text = f"🛒 *Оформление заказа*\n📦 Товар: {product_name}\n\n" if action == "order" else ""
		prompt_text = f"{text}👤 Введите ваше имя:"
		cat_id = data.get("category_id")
		p_idx = data.get("p_idx", 0)
		back_data = f"page_{cat_id}_{p_idx}" if cat_id is not None else "main"
		msg = await safe_edit_text(cb, prompt_text, reply_markup=get_form_nav_kb(back_data), parse_mode="Markdown")
		if msg:
			await add_msg_ids(state, msg.message_id)
	
	elif step == "phone":
		await state.set_state(ContactStates.waiting_for_phone)
		msg = await safe_edit_text(cb, "📱 Введите ваш номер телефона:", reply_markup=get_form_nav_kb("form_back_name"))
		if msg:
			await add_msg_ids(state, msg.message_id)
	
	await cb.answer()


@router.message(ContactStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
	data = await state.get_data()
	msg_ids = data.get("msg_ids", [])
	
	# Убираем клавиатуру у предыдущего сообщения бота
	if msg_ids:
		try: await message.bot.edit_message_reply_markup(chat_id=message.chat.id, message_id=msg_ids[-1], reply_markup=None)
		except Exception: pass

	await state.update_data(client_name=message.text)
	await add_msg_ids(state, message.message_id)

	await state.set_state(ContactStates.waiting_for_phone)
	# Кнопка назад к имени
	prompt = await message.answer("📱 Введите ваш номер телефона:", reply_markup=get_form_nav_kb("form_back_name"))
	await add_msg_ids(state, prompt.message_id)


@router.message(ContactStates.waiting_for_phone)
async def process_phone(message: Message, state: FSMContext):
	data = await state.get_data()
	msg_ids = data.get("msg_ids", [])
	
	# Убираем клавиатуру у предыдущего сообщения бота
	if msg_ids:
		try: await message.bot.edit_message_reply_markup(chat_id=message.chat.id, message_id=msg_ids[-1], reply_markup=None)
		except Exception: pass

	phone_digits = "".join(filter(str.isdigit, message.text))

	if not re.match(PHONE_PATTERN, message.text) or len(phone_digits) < 10:
		await add_msg_ids(state, message.message_id)
		error_msg = await message.answer("❌ Неверный формат. Введите номер: +7 (999) 000-00-00")
		await add_msg_ids(state, error_msg.message_id)
		return

	await state.update_data(client_phone=message.text)
	await add_msg_ids(state, message.message_id)

	if data.get("action") == "order":
		await state.set_state(ContactStates.waiting_for_comment)
		# Кнопка назад к телефону
		prompt = await message.answer("📝 Напишите пожелания к заказу (или '-' если нет):", reply_markup=get_form_nav_kb("form_back_phone"))
		await add_msg_ids(state, prompt.message_id)
	else:
		await save_lead_and_finish(message, state, comment="Заявка на консультацию")


@router.message(ContactStates.waiting_for_comment)
async def process_comment(message: Message, state: FSMContext):
	comment = None if message.text.strip() == '-' else message.text
	data = await state.get_data()
	msg_ids = data.get("msg_ids", [])
	
	# Убираем клавиатуру у предыдущего сообщения бота
	if msg_ids:
		try: await message.bot.edit_message_reply_markup(chat_id=message.chat.id, message_id=msg_ids[-1], reply_markup=None)
		except Exception: pass

	await add_msg_ids(state, message.message_id)
	await save_lead_and_finish(message, state, comment=comment)


async def save_lead_and_finish(message: Message, state: FSMContext, comment: str = None):
	"""Финальная функция сохранения в БД и уведомления"""
	data = await state.get_data()
	final_comment = comment  # Больше не дублируем название товара в комментарии

	lead_data_db = {
		"user_id": message.from_user.id,
		"client_name": data.get("client_name"),
		"client_phone": data.get("client_phone"),
		"product_id": data.get("product_id"),
		"category_id": data.get("category_id"),
		"comment": final_comment,
		"status": "new"
	}

	try:
		new_lead = await crud.create_lead(lead_data_db)
		# Для уведомления добавляем название товара
		lead_data_notify = lead_data_db.copy()
		lead_data_notify["product_name"] = data.get("product_name")
		await notify_admin(message.bot, lead_data_notify, new_lead.id)
		await delete_messages(message.bot, message.chat.id, data.get("msg_ids", []))

		thanks_text = "✅ Ваша заявка принята!" if data.get("action") == "consult" else "✅ Ваш заказ принят!"
		await message.answer(
			f"{thanks_text}\nМенеджер свяжется с вами в ближайшее время.",
			reply_markup=main_menu_keyboard()
		)
		await state.clear()
	except Exception as e:
		log_error(e, "Ошибка при сохранении заявки")
		await message.answer("❌ Произошла ошибка. Попробуйте еще раз.")
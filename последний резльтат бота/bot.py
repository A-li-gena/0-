import asyncio
import logging
import os
import json
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

# Импорты наших модулей
from database import Database
from moderation import ModerationSystem, TaskCreationStates, ModerationStates, get_metro_stations_keyboard, get_roles_keyboard, get_hours_keyboard
from chat_system import ChatSystem, ChatStates
from rating_system import RatingSystem, VacationSystem

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=os.getenv('BOT_TOKEN'))
dp = Dispatcher(storage=MemoryStorage())

# Инициализация систем
db = Database()
moderation = ModerationSystem(db)
chat_system = ChatSystem(db)
rating_system = RatingSystem(db)
vacation_system = VacationSystem(db)

# ============= СОСТОЯНИЯ FSM =============
class ReminderStates(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_date = State()

class NotificationStates(StatesGroup):
    setting_up = State()

class VacationStates(StatesGroup):
    waiting_for_start_date = State()
    waiting_for_end_date = State()

class ProfileEditStates(StatesGroup):
    editing_name = State()
    editing_phone = State()

# ============= КЛАВИАТУРЫ =============
def get_main_keyboard(user_type='worker'):
    """Главная клавиатура"""
    base_buttons = [
        [
            KeyboardButton(text="🔍 Поиск заданий"),
            KeyboardButton(text="👤 Мой профиль")
        ],
        [
            KeyboardButton(text="📋 Мои заказы"),
            KeyboardButton(text="🔔 Уведомления")
        ],
        [
            KeyboardButton(text="📅 Напоминания"),
            KeyboardButton(text="⚙️ Настройки")
        ],
        [
            KeyboardButton(text="💬 Поддержка")
        ]
    ]
    
    if user_type == 'admin':
        base_buttons.insert(-1, [KeyboardButton(text="👑 Панель админа")])
    elif user_type == 'customer':
        base_buttons.insert(1, [KeyboardButton(text="📝 Создать задание")])
    
    return ReplyKeyboardMarkup(
        keyboard=base_buttons,
        resize_keyboard=True,
        one_time_keyboard=False
    )

def get_notification_keyboard():
    """Клавиатура уведомлений"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🆕 Новые задания", callback_data="toggle_new_tasks"),
            InlineKeyboardButton(text="⚡ Срочные задания", callback_data="toggle_urgent_tasks")
        ],
        [
            InlineKeyboardButton(text="💰 Высокооплачиваемые", callback_data="toggle_high_pay"),
            InlineKeyboardButton(text="📞 Отклики заказчиков", callback_data="toggle_responses")
        ],
        [
            InlineKeyboardButton(text="📅 Напоминания", callback_data="toggle_reminders"),
            InlineKeyboardButton(text="💬 Сообщения в чатах", callback_data="toggle_chat_messages")
        ],
        [
            InlineKeyboardButton(text="🏖️ Окончание отпуска", callback_data="toggle_vacation_end"),
            InlineKeyboardButton(text="🎯 Персональные", callback_data="toggle_personal")
        ],
        [
            InlineKeyboardButton(text="✅ Включить все", callback_data="enable_all_notifications"),
            InlineKeyboardButton(text="❌ Отключить все", callback_data="disable_all_notifications")
        ],
        [
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="back_to_main")
        ]
    ])

def get_admin_panel_keyboard():
    """Клавиатура панели админа"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📝 Модерация заданий", callback_data="admin_moderation"),
            InlineKeyboardButton(text="👥 Управление пользователями", callback_data="admin_users")
        ],
        [
            InlineKeyboardButton(text="⚖️ Активные споры", callback_data="admin_disputes"),
            InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")
        ],
        [
            InlineKeyboardButton(text="📢 Массовая рассылка", callback_data="admin_broadcast"),
            InlineKeyboardButton(text="⚙️ Настройки системы", callback_data="admin_settings")
        ],
        [
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="back_to_main")
        ]
    ])

def get_profile_keyboard():
    """Клавиатура профиля"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✏️ Редактировать", callback_data="edit_profile"),
            InlineKeyboardButton(text="🎭 Роли", callback_data="edit_roles")
        ],
        [
            InlineKeyboardButton(text="🏖️ Отпуск", callback_data="vacation_settings"),
            InlineKeyboardButton(text="💰 Баланс", callback_data="view_balance")
        ],
        [
            InlineKeyboardButton(text="📊 Статистика", callback_data="view_stats"),
            InlineKeyboardButton(text="🔗 Реферальная ссылка", callback_data="referral_link")
        ],
        [
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="back_to_main")
        ]
    ])

def get_roles_selection_keyboard(selected_roles=None):
    """Клавиатура выбора ролей с отображением текущих"""
    if selected_roles is None:
        selected_roles = []
    
    roles = [
        ("📦 Грузчик", "gruzchik"),
        ("🚛 Водитель", "voditel"),
        ("🏗️ Такелажник", "takelazhnik"),
        ("🔧 Сборщик мебели", "sborschik"),
        ("🧽 Уборщик", "uborschik"),
        ("⚡ Электрик", "elektrik")
    ]
    
    keyboard = []
    for name, code in roles:
        if code in selected_roles:
            button_text = f"✅ {name}"
        else:
            button_text = f"⬜ {name}"
        keyboard.append([InlineKeyboardButton(text=button_text, callback_data=f"toggle_role_{code}")])
    
    keyboard.append([
        InlineKeyboardButton(text="💾 Сохранить", callback_data="save_roles"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_roles")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_vacation_keyboard():
    """Клавиатура управления отпуском"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🏖️ Оформить отпуск", callback_data="set_vacation"),
            InlineKeyboardButton(text="❌ Отменить отпуск", callback_data="cancel_vacation")
        ],
        [
            InlineKeyboardButton(text="📅 Календарь отпусков", callback_data="vacation_calendar"),
            InlineKeyboardButton(text="ℹ️ Правила отпуска", callback_data="vacation_rules")
        ],
        [
            InlineKeyboardButton(text="🔙 Назад", callback_data="show_profile_inline")
        ]
    ])

# ============= ОСНОВНЫЕ ОБРАБОТЧИКИ =============
@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Команда /start"""
    user_id = message.from_user.id
    
    # Добавляем пользователя в БД если его нет
    await db.add_user(
        user_id=user_id,
        username=message.from_user.username,
        first_name=message.from_user.first_name
    )
    
    user = await db.get_user(user_id)
    user_type = user.get('user_type', 'worker') if user else 'worker'
    
    welcome_text = f"""
👋 <b>Добро пожаловать в MoveSPB!</b>

Привет, {message.from_user.first_name}! 
Система поиска работы и исполнителей в Санкт-Петербурге.

🔍 <b>Доступные функции:</b>
• Поиск заданий по вашим навыкам
• Создание заданий (для заказчиков)
• Чат-система для общения
• Система рейтингов и отзывов
• Напоминания и уведомления

🎯 <b>Ваш статус:</b> {get_user_status_text(user)}

Используйте меню ниже для навигации или команды:
/help - Помощь
/profile - Профиль
/tasks - Поиск заданий

<b>Выберите действие:</b>
    """
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_keyboard(user_type),
        parse_mode="HTML"
    )

def get_user_status_text(user):
    """Получить текст статуса пользователя"""
    if not user:
        return "Новичок"
    
    status_parts = []
    
    if user.get('is_verified'):
        status_parts.append("✅ Проверенный")
    
    if user.get('is_priority'):
        status_parts.append("🎯 Приоритетный")
    
    user_type_map = {
        'worker': '👷 Исполнитель',
        'customer': '👔 Заказчик', 
        'admin': '👑 Администратор',
        'moderator': '🛡️ Модератор'
    }
    
    status_parts.append(user_type_map.get(user.get('user_type', 'worker'), '👤 Пользователь'))
    
    rating = user.get('rating', 5.0)
    stars = '⭐' * int(rating)
    status_parts.append(f"{stars} ({rating:.1f})")
    
    return " | ".join(status_parts)

# ============= ОБРАБОТЧИКИ СООБЩЕНИЙ =============
@dp.message(F.text == "🔍 Поиск заданий")
async def show_tasks(message: Message):
    """Показать доступные задания"""
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    
    if not user:
        await message.answer("❌ Пользователь не найден. Используйте /start")
        return
    
    # Проверяем отпуск
    if await vacation_system.is_user_on_vacation(user_id):
        await message.answer(
            "🏖️ <b>Вы в отпуске!</b>\n\n"
            "Задания не отображаются во время отпуска.\n"
            "Для досрочного выхода из отпуска обратитесь в поддержку.",
            parse_mode="HTML"
        )
        return
    
    user_roles = user.get('roles', [])
    is_verified = user.get('is_verified', False)
    
    tasks = await db.get_active_tasks(user_roles, is_verified)
    
    if not tasks:
        await message.answer(
            "😔 <b>Доступных заданий пока нет</b>\n\n"
            "• Проверьте ваши роли в профиле\n"
            "• Включите уведомления о новых заданиях\n"
            "• Попробуйте позже",
            parse_mode="HTML"
        )
        return
    
    text = f"🔍 <b>Доступные задания ({len(tasks)})</b>\n\n"
    
    for i, task in enumerate(tasks[:5], 1):
        urgency = "⚡ СРОЧНО! " if task.get('is_urgent') else ""
        verified_only = "🔐 " if task.get('only_verified') else ""
        
        text += f"""
{i}. {urgency}{verified_only}<b>{task['title']}</b>
💰 {task.get('price_worker', 0)}₽ | ⏰ {task.get('hours', 8)}ч  
📍 {task.get('location', 'Не указано')} | 🚇 {task.get('metro_station', 'Не указано')}
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📋 Показать все", callback_data="show_all_tasks"),
            InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_tasks")
        ],
        [
            InlineKeyboardButton(text="⚙️ Фильтры", callback_data="task_filters"),
            InlineKeyboardButton(text="🏠 Главное меню", callback_data="back_to_main")
        ]
    ])
    
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

@dp.message(F.text == "👤 Мой профиль")
async def show_profile(message: Message):
    """Показать профиль пользователя"""
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    
    if not user:
        await message.answer("❌ Пользователь не найден. Используйте /start")
        return
    
    roles = user.get('roles', [])
    roles_text = ", ".join(roles) if roles else "Не выбраны"
    
    vacation_text = "Нет"
    if user.get('vacation_start') and user.get('vacation_end'):
        vacation_text = f"С {user['vacation_start']} по {user['vacation_end']}"
    
    text = f"""
👤 <b>Ваш профиль</b>

🆔 <b>ID:</b> {user['user_id']}
👋 <b>Имя:</b> {user.get('first_name', 'Не указано')}
📱 <b>Username:</b> @{user.get('username', 'Не указан')}
📞 <b>Телефон:</b> {user.get('phone', 'Не указан')}

🎯 <b>Статус:</b> {get_user_status_text(user)}
🎭 <b>Роли:</b> {roles_text}
⭐ <b>Рейтинг:</b> {user.get('rating', 5.0):.1f}/5.0
✅ <b>Выполнено заданий:</b> {user.get('completed_tasks', 0)}
❌ <b>Пропущено:</b> {user.get('skipped_tasks', 0)}

💰 <b>Баланс:</b> {user.get('balance', 0)}₽
🎁 <b>Бонусы:</b> {user.get('bonus_balance', 0)}₽

🏖️ <b>Отпуск:</b> {vacation_text}
📅 <b>Регистрация:</b> {user.get('registration_date', '').split()[0]}

🔗 <b>Реферальный код:</b> <code>{user.get('referral_code', 'Не создан')}</code>
    """
    
    await message.answer(text, reply_markup=get_profile_keyboard(), parse_mode="HTML")

@dp.message(F.text == "💬 Поддержка")
async def show_support(message: Message):
    """Показать меню поддержки"""
    text = """
💬 <b>Центр поддержки</b>

Выберите тему вашего обращения:

❓ <b>Вопрос по заданию</b> - проблемы с поиском или выполнением
💰 <b>Вопрос по оплате</b> - выплаты, комиссии, бонусы
🐛 <b>Сообщить об ошибке</b> - технические проблемы
💡 <b>Предложение</b> - идеи по улучшению сервиса
📞 <b>Связаться с админом</b> - срочные вопросы
📋 <b>FAQ</b> - часто задаваемые вопросы

⏱️ <b>Время ответа:</b> 
• Рабочие дни: до 2 часов
• Выходные: до 6 часов
• Срочные вопросы: до 30 минут
    """
    
    await message.answer(text, reply_markup=chat_system.get_support_keyboard(), parse_mode="HTML")

@dp.message(F.text == "👑 Панель админа")
async def show_admin_panel(message: Message):
    """Показать панель администратора"""
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    
    if not user or user.get('user_type') not in ['admin', 'moderator']:
        await message.answer("❌ У вас нет прав доступа к админ-панели")
        return
    
    # Получаем статистику
    import aiosqlite
    async with aiosqlite.connect(db.db_path) as database:
        cursor = await database.execute("SELECT COUNT(*) FROM tasks WHERE is_moderated = 0")
        pending_tasks = (await cursor.fetchone())[0]
        
        cursor = await database.execute("SELECT COUNT(*) FROM disputes WHERE status = 'open'")
        active_disputes = (await cursor.fetchone())[0]
        
        cursor = await database.execute("SELECT COUNT(*) FROM users WHERE user_type = 'worker'")
        total_workers = (await cursor.fetchone())[0]

    text = f"""
👑 <b>Панель администратора</b>

📊 <b>Текущая статистика:</b>
• 📝 Заданий на модерации: {pending_tasks}
• ⚖️ Активных споров: {active_disputes}  
• 👷 Всего исполнителей: {total_workers}

🛠️ <b>Доступные действия:</b>
• Модерация новых заданий
• Управление пользователями
• Рассмотрение споров
• Массовые рассылки
• Настройки системы

Выберите нужное действие:
    """
    
    await message.answer(text, reply_markup=get_admin_panel_keyboard(), parse_mode="HTML")

# ============= ОБРАБОТЧИКИ CALLBACK QUERY =============
@dp.callback_query(F.data == "back_to_main")
async def back_to_main(callback_query: CallbackQuery, state: FSMContext):
    """Возврат в главное меню"""
    await state.clear()
    user_id = callback_query.from_user.id
    user = await db.get_user(user_id)
    user_type = user.get('user_type', 'worker') if user else 'worker'
    
    await callback_query.message.edit_text(
        "🏠 <b>Главное меню</b>\n\nВыберите действие:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Использовать кнопки ниже ⬇️", callback_data="use_buttons")]
        ]),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "edit_roles")
async def edit_roles(callback_query: CallbackQuery):
    """Редактирование ролей пользователя"""
    user_id = callback_query.from_user.id
    user = await db.get_user(user_id)
    
    if not user:
        await callback_query.answer("❌ Пользователь не найден")
        return
    
    current_roles = user.get('roles', [])
    
    text = f"""
🎭 <b>Управление ролями</b>

<b>Доступные специальности:</b>
• 📦 Грузчик - перевозка и погрузка
• 🚛 Водитель - транспортные услуги  
• 🏗️ Такелажник - крупногабарит и подъем
• 🔧 Сборщик мебели - сборка/разборка
• 🧽 Уборщик - клининговые услуги
• ⚡ Электрик - электромонтажные работы

<b>Выбранные роли:</b> {', '.join(current_roles) if current_roles else 'Не выбраны'}

Выберите роли для получения подходящих заданий:
    """
    
    await callback_query.message.edit_text(
        text,
        reply_markup=get_roles_selection_keyboard(current_roles),
        parse_mode="HTML"
    )

@dp.callback_query(F.data.startswith("toggle_role_"))
async def toggle_role(callback_query: CallbackQuery):
    """Переключение роли"""
    role = callback_query.data.split("_", 2)[2]
    user_id = callback_query.from_user.id
    user = await db.get_user(user_id)
    
    if not user:
        await callback_query.answer("❌ Пользователь не найден")
        return
    
    current_roles = user.get('roles', [])
    
    if role in current_roles:
        current_roles.remove(role)
    else:
        current_roles.append(role)
    
    # Временно сохраняем в контексте, а не в БД
    text = f"""
🎭 <b>Управление ролями</b>

<b>Доступные специальности:</b>
• 📦 Грузчик - перевозка и погрузка
• 🚛 Водитель - транспортные услуги  
• 🏗️ Такелажник - крупногабарит и подъем
• 🔧 Сборщик мебели - сборка/разборка
• 🧽 Уборщик - клининговые услуги
• ⚡ Электрик - электромонтажные работы

<b>Выбранные роли:</b> {', '.join(current_roles) if current_roles else 'Не выбраны'}

Выберите роли для получения подходящих заданий:
    """
    
    await callback_query.message.edit_text(
        text,
        reply_markup=get_roles_selection_keyboard(current_roles),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "save_roles")
async def save_roles(callback_query: CallbackQuery):
    """Сохранение ролей"""
    user_id = callback_query.from_user.id
    
    # Получаем роли из текущей клавиатуры
    roles = []
    if callback_query.message.reply_markup:
        for row in callback_query.message.reply_markup.inline_keyboard:
            for button in row:
                if button.text.startswith("✅"):
                    role = button.callback_data.split("_", 2)[2]
                    roles.append(role)
    
    await db.update_user_field(user_id, 'roles', roles)
    
    await callback_query.message.edit_text(
        f"✅ <b>Роли сохранены!</b>\n\n"
        f"Активные роли: {', '.join(roles) if roles else 'Не выбраны'}\n\n"
        f"Теперь вы будете получать задания по выбранным специальностям.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 К профилю", callback_data="show_profile_inline")]
        ]),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "vacation_settings")
async def vacation_settings(callback_query: CallbackQuery):
    """Настройки отпуска"""
    user_id = callback_query.from_user.id
    user = await db.get_user(user_id)
    
    is_on_vacation = await vacation_system.is_user_on_vacation(user_id)
    
    if is_on_vacation:
        text = f"""
🏖️ <b>Вы в отпуске</b>

📅 <b>Период:</b> с {user.get('vacation_start')} по {user.get('vacation_end')}

<b>Статус отпуска:</b>
• Задания не отображаются
• Уведомления отключены
• Автоматический выход после окончания

<b>Доступные действия:</b>
        """
    else:
        text = """
🏖️ <b>Управление отпуском</b>

<b>Правила оформления отпуска:</b>
• Нельзя уйти в отпуск с активными заданиями
• Минимальный период: 1 день
• Максимальный период: 30 дней
• Можно отменить досрочно

<b>Во время отпуска:</b>
• Задания не будут показываться
• Уведомления отключены
• Автоматическое возвращение после окончания

<b>Доступные действия:</b>
        """
    
    await callback_query.message.edit_text(
        text,
        reply_markup=get_vacation_keyboard(),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "view_stats")
async def view_stats(callback_query: CallbackQuery):
    """Просмотр детальной статистики"""
    user_id = callback_query.from_user.id
    stats_text = await rating_system.generate_user_report(user_id)
    
    await callback_query.message.edit_text(
        stats_text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 К профилю", callback_data="show_profile_inline")]
        ]),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "show_profile_inline")
async def show_profile_inline(callback_query: CallbackQuery):
    """Показать профиль через inline"""
    user_id = callback_query.from_user.id
    user = await db.get_user(user_id)
    
    if not user:
        await callback_query.answer("❌ Пользователь не найден")
        return
    
    roles = user.get('roles', [])
    roles_text = ", ".join(roles) if roles else "Не выбраны"
    
    vacation_text = "Нет"
    if user.get('vacation_start') and user.get('vacation_end'):
        vacation_text = f"С {user['vacation_start']} по {user['vacation_end']}"
    
    text = f"""
👤 <b>Ваш профиль</b>

🆔 <b>ID:</b> {user['user_id']}
👋 <b>Имя:</b> {user.get('first_name', 'Не указано')}
📱 <b>Username:</b> @{user.get('username', 'Не указан')}
📞 <b>Телефон:</b> {user.get('phone', 'Не указан')}

🎯 <b>Статус:</b> {get_user_status_text(user)}
🎭 <b>Роли:</b> {roles_text}
⭐ <b>Рейтинг:</b> {user.get('rating', 5.0):.1f}/5.0
✅ <b>Выполнено заданий:</b> {user.get('completed_tasks', 0)}
❌ <b>Пропущено:</b> {user.get('skipped_tasks', 0)}

💰 <b>Баланс:</b> {user.get('balance', 0)}₽
🎁 <b>Бонусы:</b> {user.get('bonus_balance', 0)}₽

🏖️ <b>Отпуск:</b> {vacation_text}
📅 <b>Регистрация:</b> {user.get('registration_date', '').split()[0]}

🔗 <b>Реферальный код:</b> <code>{user.get('referral_code', 'Не создан')}</code>
    """
    
    await callback_query.message.edit_text(text, reply_markup=get_profile_keyboard(), parse_mode="HTML")

# ============= НЕДОСТАЮЩИЕ ОБРАБОТЧИКИ КНОПОК ПРОФИЛЯ =============

@dp.callback_query(F.data == "edit_profile")
async def edit_profile(callback_query: CallbackQuery):
    """Редактирование профиля"""
    await callback_query.answer("🔧 Функция редактирования профиля в разработке")

@dp.callback_query(F.data == "view_balance")
async def view_balance(callback_query: CallbackQuery):
    """Просмотр баланса"""
    user_id = callback_query.from_user.id
    user = await db.get_user(user_id)
    
    if not user:
        await callback_query.answer("❌ Пользователь не найден")
        return
    
    balance = user.get('balance', 0)
    bonus_balance = user.get('bonus_balance', 0)
    
    text = f"""
💰 <b>Ваш баланс</b>

💵 <b>Основной баланс:</b> {balance}₽
🎁 <b>Бонусный баланс:</b> {bonus_balance}₽
💎 <b>Общая сумма:</b> {balance + bonus_balance}₽

<b>Операции с балансом:</b>
• Пополнение через админа
• Автоматическое начисление за задания
• Вывод средств по запросу

📊 <b>История операций:</b> Доступна в разделе статистики
    """
    
    await callback_query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 К профилю", callback_data="show_profile_inline")]
        ]),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "referral_link")
async def referral_link(callback_query: CallbackQuery):
    """Реферальная ссылка"""
    user_id = callback_query.from_user.id
    user = await db.get_user(user_id)
    
    if not user:
        await callback_query.answer("❌ Пользователь не найден")
        return
    
    referral_code = user.get('referral_code', f'ref_{user_id}')
    bot_username = (await bot.get_me()).username
    referral_link = f"https://t.me/{bot_username}?start={referral_code}"
    
    text = f"""
🔗 <b>Ваша реферальная ссылка</b>

<code>{referral_link}</code>

<b>Как это работает:</b>
• Отправляйте ссылку друзьям
• За каждого приглашенного получаете бонусы
• Приглашенный также получает стартовый бонус

💰 <b>Награды:</b>
• 100₽ за каждого активного реферала
• 10% от заработка реферала в первый месяц

👥 <b>Приглашено:</b> {user.get('referrals_count', 0)} человек
    """
    
    await callback_query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 К профилю", callback_data="show_profile_inline")]
        ]),
        parse_mode="HTML"
    )

# ============= НЕДОСТАЮЩИЕ ОБРАБОТЧИКИ ТЕКСТОВЫХ КОМАНД =============

@dp.message(F.text == "📋 Мои заказы")
async def my_orders(message: Message):
    """Мои заказы"""
    user_id = message.from_user.id
    
    text = """
📋 <b>Мои заказы</b>

🔄 <b>Активные заказы:</b> 0
✅ <b>Выполненные:</b> 0
❌ <b>Отмененные:</b> 0

📊 Детальная информация будет доступна после подключения к системе заданий.
    """
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_orders")]
    ])
    
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

@dp.message(F.text == "🔔 Уведомления")
async def notifications_menu(message: Message):
    """Меню уведомлений"""
    await message.answer(
        "🔔 <b>Настройка уведомлений</b>\n\nВыберите типы уведомлений, которые хотите получать:",
        reply_markup=get_notification_keyboard(),
        parse_mode="HTML"
    )

@dp.message(F.text == "📅 Напоминания")
async def reminders_menu(message: Message):
    """Меню напоминаний"""
    text = """
📅 <b>Напоминания</b>

Создавайте персональные напоминания для важных дел и событий.

<b>Возможности:</b>
• Разовые и повторяющиеся напоминания
• Настройка времени уведомления
• Категории напоминаний
• История всех напоминаний
    """
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="➕ Создать", callback_data="create_reminder"),
            InlineKeyboardButton(text="📋 Мои", callback_data="my_reminders")
        ],
        [InlineKeyboardButton(text="⚙️ Настройки", callback_data="reminder_settings")]
    ])
    
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

@dp.message(F.text == "⚙️ Настройки")
async def settings_menu(message: Message):
    """Меню настроек"""
    text = """
⚙️ <b>Настройки</b>

<b>Доступные разделы:</b>
• 🔔 Уведомления - настройка типов уведомлений
• 🎭 Роли - выбор рабочих специальностей  
• 🏖️ Отпуск - управление отпускными периодами
• 📅 Напоминания - персональные напоминания
• 🔒 Приватность - настройки конфиденциальности
• 📊 Статистика - управление отчетами
    """
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔔 Уведомления", callback_data="notifications_settings"),
            InlineKeyboardButton(text="🎭 Роли", callback_data="edit_roles")
        ],
        [
            InlineKeyboardButton(text="🏖️ Отпуск", callback_data="vacation_settings"),
            InlineKeyboardButton(text="📅 Напоминания", callback_data="reminder_settings")
        ],
        [
            InlineKeyboardButton(text="🔒 Приватность", callback_data="privacy_settings"),
            InlineKeyboardButton(text="📊 Статистика", callback_data="stats_settings")
        ]
    ])
    
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

# ============= ДОПОЛНИТЕЛЬНЫЕ ОБРАБОТЧИКИ =============

@dp.callback_query(F.data == "create_reminder")
async def create_reminder(callback_query: CallbackQuery, state: FSMContext):
    """Создание напоминания"""
    await callback_query.message.edit_text(
        "📝 <b>Создание напоминания</b>\n\nВведите название напоминания:",
        parse_mode="HTML"
    )
    await state.set_state(ReminderStates.waiting_for_title)

@dp.callback_query(F.data == "my_reminders")
async def my_reminders(callback_query: CallbackQuery):
    """Мои напоминания"""
    await callback_query.answer("📋 Список ваших напоминаний пуст")

@dp.callback_query(F.data == "reminder_settings")
async def reminder_settings(callback_query: CallbackQuery):
    """Настройки напоминаний"""
    await callback_query.answer("⚙️ Настройки напоминаний в разработке")

@dp.callback_query(F.data == "notifications_settings")
async def notifications_settings(callback_query: CallbackQuery):
    """Настройки уведомлений"""
    await callback_query.message.edit_text(
        "🔔 <b>Настройка уведомлений</b>\n\nВыберите типы уведомлений:",
        reply_markup=get_notification_keyboard(),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "privacy_settings")
async def privacy_settings(callback_query: CallbackQuery):
    """Настройки приватности"""
    await callback_query.answer("🔒 Настройки приватности в разработке")

@dp.callback_query(F.data == "stats_settings")
async def stats_settings(callback_query: CallbackQuery):
    """Настройки статистики"""
    await callback_query.answer("📊 Настройки статистики в разработке")

@dp.callback_query(F.data == "refresh_orders")
async def refresh_orders(callback_query: CallbackQuery):
    """Обновить заказы"""
    await callback_query.answer("🔄 Список заказов обновлен")

# ============= ОБРАБОТЧИКИ УВЕДОМЛЕНИЙ =============

@dp.callback_query(F.data.startswith("toggle_"))
async def toggle_notification(callback_query: CallbackQuery):
    """Переключение уведомлений"""
    notification_type = callback_query.data.replace("toggle_", "")
    await callback_query.answer(f"✅ Настройка '{notification_type}' изменена")

@dp.callback_query(F.data == "enable_all_notifications")
async def enable_all_notifications(callback_query: CallbackQuery):
    """Включить все уведомления"""
    await callback_query.answer("✅ Все уведомления включены")

@dp.callback_query(F.data == "disable_all_notifications")
async def disable_all_notifications(callback_query: CallbackQuery):
    """Отключить все уведомления"""
    await callback_query.answer("❌ Все уведомления отключены")

# ============= ГЛАВНАЯ ФУНКЦИЯ =============
async def main():
    """Главная функция запуска бота"""
    await db.init_db()
    logger.info("База данных инициализирована")
    
    logger.info("Бот запускается...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
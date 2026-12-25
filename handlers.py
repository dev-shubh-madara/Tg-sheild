import logging
from datetime import datetime, timezone
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import REQUIRED_CHATS, DEVELOPER_USERNAME, ADMIN_IDS
from db import users, accounts, events
from keyboards import main_menu, back_menu, join_keyboard

router = Router()

class AddAccount(StatesGroup):
    label = State()

async def membership_ok(bot, user_id: int) -> bool:
    for chat in REQUIRED_CHATS:
        try:
            member = await bot.get_chat_member(chat_id=chat["id"], user_id=user_id)
            if member.status in ("left", "kicked"):
                return False
            # A restricted user may no longer be in the chat.
            if member.status == "restricted" and not member.is_member:
                return False
        except Exception:
            logging.warning("Membership check failed for %s", chat["id"], exc_info=True)
            # Fail closed: a misconfigured bot/admin permission must not bypass the gate.
            return False
    return True

async def ensure_user(user):
    await users.update_one(
        {"telegram_id": user.id},
        {"$set": {"telegram_id": user.id, "username": user.username,
                  "first_name": user.first_name, "updated_at": datetime.now(timezone.utc)},
         "$setOnInsert": {"created_at": datetime.now(timezone.utc), "promo_opt_in": False}},
        upsert=True
    )

async def show_home(target, user):
    await ensure_user(user)
    text = (
        f"🛡 <b>TG Shield</b>\n\n"
        f"Welcome, {user.first_name or 'there'}!\n"
        "Your Telegram account-security companion.\n\n"
        "Manage account labels, review safety guidance and keep a record of security checks.\n\n"
        "⚠️ TG Shield never asks for Telegram OTPs, passwords, API hashes or string sessions."
    )
    if isinstance(target, Message):
        await target.answer(text, reply_markup=main_menu())
    else:
        await target.message.edit_text(text, reply_markup=main_menu())

@router.message(CommandStart())
async def start(message: Message):
    await ensure_user(message.from_user)
    if not await membership_ok(message.bot, message.from_user.id):
        await message.answer(
            "👋 Welcome to <b>TG Shield</b>!\n\nJoin our required channels and group to continue.",
            reply_markup=join_keyboard()
        )
        return
    await show_home(message, message.from_user)

@router.callback_query(F.data == "check_join")
async def check_join(call: CallbackQuery):
    if await membership_ok(call.bot, call.from_user.id):
        await call.answer("Membership verified!")
        await show_home(call, call.from_user)
    else:
        await call.answer("Please join all required channels and the group first.", show_alert=True)

@router.callback_query(F.data == "home")
async def home(call: CallbackQuery):
    if not await membership_ok(call.bot, call.from_user.id):
        await call.message.edit_text("Please complete the membership check.", reply_markup=join_keyboard())
        return
    await show_home(call, call.from_user)

@router.callback_query(F.data == "accounts")
async def account_menu(call: CallbackQuery):
    count = await accounts.count_documents({"owner_id": call.from_user.id})
    kb = InlineKeyboardBuilder()
    kb.button(text="➕ Add account label", callback_data="account_add")
    kb.button(text="📋 List my accounts", callback_data="account_list")
    kb.button(text="⬅️ Main menu", callback_data="home")
    kb.adjust(1)
    await call.message.edit_text(
        f"🗂 <b>My Accounts</b>\n\nSaved account labels: <b>{count}</b>\n\n"
        "This stores labels and notes only. It does not connect to or control Telegram accounts.",
        reply_markup=kb.as_markup()
    )
    await call.answer()

@router.callback_query(F.data == "account_add")
async def account_add(call: CallbackQuery, state: FSMContext):
    await state.set_state(AddAccount.label)
    await call.message.answer("Send a nickname for this account (for example, “Work account”). Do not send phone numbers, OTPs or login credentials.")
    await call.answer()

@router.message(AddAccount.label)
async def save_account(message: Message, state: FSMContext):
    label = (message.text or "").strip()
    if not label or len(label) > 40:
        await message.answer("Please send a label between 1 and 40 characters.")
        return
    now = datetime.now(timezone.utc)
    try:
        await accounts.insert_one({"owner_id": message.from_user.id, "label": label, "created_at": now})
    except Exception:
        await message.answer("That label already exists. Choose another one.")
        await state.clear()
        return
    await events.insert_one({"owner_id": message.from_user.id, "event": "account_label_added", "detail": label, "created_at": now})
    await state.clear()
    await message.answer(f"✅ Saved account label: <b>{label}</b>", reply_markup=main_menu())

@router.callback_query(F.data == "account_list")
async def account_list(call: CallbackQuery):
    cursor = accounts.find({"owner_id": call.from_user.id}).sort("created_at", -1)
    rows = await cursor.to_list(length=50)
    if not rows:
        text = "You haven't saved any account labels yet."
    else:
        text = "🗂 <b>Your saved account labels</b>\n\n" + "\n".join(
            f"• {r['label']}" for r in rows
        )
    await call.message.edit_text(text, reply_markup=back_menu())
    await call.answer()

@router.callback_query(F.data == "security")
async def security(call: CallbackQuery):
    text = (
        "🛡 <b>Security Check</b>\n\n"
        "TG Shield cannot inspect your Telegram sessions directly.\n\n"
        "Open Telegram → Settings → Devices (or Active Sessions).\n"
        "Review devices you recognize. Terminate unknown sessions from an older trusted device where Telegram permits it.\n\n"
        "Enable Two-Step Verification and secure your recovery email."
    )
    await call.message.edit_text(text, reply_markup=back_menu())
    await call.answer()

@router.callback_query(F.data == "recovery")
async def recovery(call: CallbackQuery):
    text = (
        "📖 <b>Recovery Guide</b>\n\n"
        "1. Use Telegram's official app or website to sign in.\n"
        "2. Follow the verification method Telegram offers.\n"
        "3. Never give an OTP, password or session string to a bot or person.\n"
        "4. If you still have an authorized device, keep it signed in while securing the account.\n"
        "5. Use Telegram's official FAQ: https://telegram.org/faq\n\n"
        "TG Shield cannot retrieve OTPs or bypass Telegram security limits."
    )
    await call.message.edit_text(text, reply_markup=back_menu(), disable_web_page_preview=True)
    await call.answer()

@router.callback_query(F.data == "history")
async def history(call: CallbackQuery):
    rows = await events.find({"owner_id": call.from_user.id}).sort("created_at", -1).to_list(length=10)
    if not rows:
        text = "📜 <b>Activity History</b>\n\nNo activity recorded yet."
    else:
        lines = []
        for r in rows:
            when = r["created_at"].strftime("%d %b %Y %H:%M UTC")
            lines.append(f"• {r['event']} — {when}")
        text = "📜 <b>Recent Activity</b>\n\n" + "\n".join(lines)
    await call.message.edit_text(text, reply_markup=back_menu())
    await call.answer()

@router.callback_query(F.data == "settings")
async def settings(call: CallbackQuery):
    doc = await users.find_one({"telegram_id": call.from_user.id}) or {}
    enabled = doc.get("promo_opt_in", False)
    kb = InlineKeyboardBuilder()
    kb.button(text=("🔕 Disable promotions" if enabled else "🔔 Enable promotions"), callback_data="promo_toggle")
    kb.button(text="⬅️ Main menu", callback_data="home")
    kb.adjust(1)
    await call.message.edit_text(
        f"⚙️ <b>Settings</b>\n\nPromotional messages: {'Enabled' if enabled else 'Disabled'}\n"
        "Security notifications are separate from promotions.",
        reply_markup=kb.as_markup()
    )
    await call.answer()

@router.callback_query(F.data == "promo_toggle")
async def promo_toggle(call: CallbackQuery):
    doc = await users.find_one({"telegram_id": call.from_user.id}) or {}
    new_value = not doc.get("promo_opt_in", False)
    await users.update_one({"telegram_id": call.from_user.id}, {"$set": {"promo_opt_in": new_value}})
    await call.answer("Promotion preference updated.")
    await settings(call)

@router.callback_query(F.data == "music")
async def music(call: CallbackQuery):
    await call.message.edit_text(
        "🎵 <b>Music Bot Development</b>\n\n"
        "Need a custom Telegram music bot? Explore our developer services and contact the developer.",
        reply_markup=back_menu()
    )
    await call.answer()

@router.callback_query(F.data == "hire")
async def hire(call: CallbackQuery):
    if DEVELOPER_USERNAME:
        text = f"💻 <b>Hire a Developer</b>\n\nFor custom Telegram bots, music bots and API development, contact @{DEVELOPER_USERNAME}."
    else:
        text = "💻 <b>Hire a Developer</b>\n\nDeveloper contact is not configured yet. Please check back later."
    await call.message.edit_text(text, reply_markup=back_menu())
    await call.answer()

@router.message(Command("id"))
async def get_id(message: Message):
    await message.answer(f"Your Telegram user ID: <code>{message.from_user.id}</code>")

@router.message(Command("stats"))
async def stats(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    total_users = await users.count_documents({})
    total_labels = await accounts.count_documents({})
    await message.answer(f"📊 <b>Bot Statistics</b>\nUsers: {total_users}\nSaved labels: {total_labels}")

@router.message(Command("broadcast", ignore_mention=True))
async def broadcast(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    body = message.text.partition(" ")[2].strip()
    if not body:
        await message.answer("Usage: /broadcast Your message")
        return
    sent = 0
    cursor = users.find({"promo_opt_in": True})
    async for user in cursor:
        try:
            await message.bot.send_message(user["telegram_id"], body)
            sent += 1
        except Exception:
            pass
    await message.answer(f"Broadcast complete. Delivered to {sent} opted-in users.")

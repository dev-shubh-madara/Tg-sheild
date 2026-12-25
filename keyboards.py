from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import FORCE_JOIN, FORCE_JOIN_GROUP, DEVELOPER_USERNAME

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🗂 My Accounts", callback_data="accounts"),
         InlineKeyboardButton(text="🛡 Security Check", callback_data="security")],
        [InlineKeyboardButton(text="📖 Recovery Guide", callback_data="recovery"),
         InlineKeyboardButton(text="📜 Activity History", callback_data="history")],
        [InlineKeyboardButton(text="🎵 Music Bots", callback_data="music"),
         InlineKeyboardButton(text="💻 Hire Developer", callback_data="hire")],
        [InlineKeyboardButton(text="⚙️ Settings", callback_data="settings")]
    ])

def back_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Main menu", callback_data="home")]
    ])

def join_keyboard():
    rows = []
    for i, chat in enumerate(FORCE_JOIN, 1):
        url = chat if chat.startswith("https://") else f"https://t.me/{chat.lstrip('@')}"
        rows.append([InlineKeyboardButton(text=f"Join channel {i}", url=url)])
    if FORCE_JOIN_GROUP:
        chat = FORCE_JOIN_GROUP
        url = chat if chat.startswith("https://") else f"https://t.me/{chat.lstrip('@')}"
        rows.append([InlineKeyboardButton(text="Join community group", url=url)])
    rows.append([InlineKeyboardButton(text="✅ I've joined — Check", callback_data="check_join")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

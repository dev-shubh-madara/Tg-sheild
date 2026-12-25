from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import REQUIRED_CHATS, DEVELOPER_USERNAME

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
    rows = [
        [InlineKeyboardButton(text=chat["button"], url=chat["link"])]
        for chat in REQUIRED_CHATS
    ]
    rows.append([InlineKeyboardButton(text="✅ I've joined — Check", callback_data="check_join")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

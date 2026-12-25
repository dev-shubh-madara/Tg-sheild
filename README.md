# TG Shield

A Telegram account-safety companion bot. It stores account labels and security-event history, provides recovery guidance, and links users to the developer's services.

## Important security design
This project deliberately does **not** collect Telegram OTPs, passwords, API hashes, phone-number login codes, or reusable Pyrogram string sessions. It does not read private Telegram chats, retrieve login codes, or remotely terminate user sessions. Users review and manage active sessions in Telegram's own Devices settings.

## Features
- Force join two channels and one group
- Main menu with My Accounts, Security Check, Recovery Guide, Activity History, Music Bots, Hire Developer and Settings
- MongoDB user records and account labels
- Promotional broadcasts only to users who opted in
- Admin `/stats`, `/broadcast`, and user `/id`

## Setup
1. Create a bot with @BotFather and copy its token.
2. Create a MongoDB Atlas database and obtain its connection URI.
3. Copy `.env.example` values into your environment or Heroku Config Vars.
4. Add the bot as an administrator in both channels and the group, with permission to view members.
5. Install dependencies: `pip install -r requirements.txt`
6. Run locally: `python bot.py`

## Heroku deployment
1. Create a Heroku app.
2. In **Settings → Config Vars**, set `BOT_TOKEN`, `MONGO_URI`, `DB_NAME`, `ADMIN_IDS`, `DEVELOPER_USERNAME` and the force-join variables listed below.
3. Push this repository to GitHub and connect it to Heroku, or deploy with the Heroku CLI.
4. Ensure the `worker` process is enabled in **Resources**. This bot uses long polling and does not need a web dyno.
5. Check logs with `heroku logs --tail`.

Example:
```bash
git init
git add .
git commit -m "Initial TG Shield bot"
heroku login
heroku create your-tg-shield-app
git push heroku main
heroku config:set BOT_TOKEN="..." MONGO_URI="..." ADMIN_IDS="123456789"
heroku ps:scale worker=1
```

## Force-join configuration
Each required chat has two variables: the ID is used to check membership, the link is used on the Join button.

| Chat | ID | Link |
|---|---|---|
| Channel 1 | `FORCE_JOIN_CHANNEL_1_ID` | `FORCE_JOIN_CHANNEL_1_LINK` |
| Channel 2 | `FORCE_JOIN_CHANNEL_2_ID` | `FORCE_JOIN_CHANNEL_2_LINK` |
| Group | `FORCE_JOIN_GROUP_ID` | `FORCE_JOIN_GROUP_LINK` |

- Private chat: set the numeric ID (`-100...`) and an invite link.
- Public chat: set the `@username` as the ID. The link can be left empty.
- Leave both variables empty to skip a chat.

The bot must be an administrator in every required chat. If a check fails, access is denied and the reason is written to the logs.

## Admin commands
- `/stats` — user and saved-label counts
- `/broadcast message` — promotional message to users who opted in only
- `/id` — show your Telegram user ID

## Notes
- Keep bot tokens and MongoDB credentials in Heroku Config Vars, never commit them.
- Use HTTPS and a strong MongoDB database password.
- This is a starter implementation. Test force-join permissions, database connectivity and bot commands in a private test group before public launch.

# PrivacyGuard V2

A Python Discord security bot with persistent SQLite settings, slash commands, moderation logging, spam/invite filtering, join-burst alerts, verification role gating, and lockdown mode.

## Requirements
- Python 3.10+
- A Discord application and bot token

## Setup
1. Create an application at https://discord.com/developers/applications and add a Bot.
2. Enable **Server Members Intent** and **Message Content Intent** under Bot → Privileged Gateway Intents.
3. Invite it using OAuth2 URL Generator with `bot` and `applications.commands` scopes. Grant View Channels, Send Messages, Manage Messages, Moderate Members, Manage Roles, and Read Message History as needed. Place the bot's role above the verification role.
4. Extract this folder and open a terminal inside it.
5. Install dependencies: `python -m pip install -r requirements.txt`
6. Copy `.env.example` to `.env` and paste the bot token into `DISCORD_TOKEN`.
7. Start it: `python bot.py`

## Slash commands
- `/privacy_setup channel` — choose security log channel.
- `/privacy_status` — view enabled modules.
- `/shield_toggle module enabled` — toggle anti-spam, anti-invite, raid alerts, or verification.
- `/shield_verify_setup role` — configure the unverified-member role and enable verification gating.
- `/shield_panel` — post a verification panel.
- `/shield_lockdown` and `/privacy_unlock` — toggle emergency message filtering.
- `/shield_warn member reason` and `/shield_warnings member` — record and review warnings.

## Important notes
- This is self-hosted source code, not a hosted service. Keep the bot process running on a host to keep the bot online.
- Never share your bot token. If it is exposed, reset it in the Developer Portal.
- PrivacyGuard's filters are intentionally conservative but can still need tuning for your community. Test in a private server first.
- Lockdown removes ordinary users' new messages while enabled; it does not change channel permission overwrites.
- Raid detection alerts moderators; it does not mass-ban new members.
- Verification is a simple button/role gate, not advanced CAPTCHA or account-age screening.

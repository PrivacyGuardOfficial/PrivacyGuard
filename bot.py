import os, re, time, asyncio, logging
from datetime import timedelta
from collections import defaultdict, deque
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
import aiosqlite

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN', '').strip()
DB_PATH = os.getenv('DATABASE_PATH', 'privacyguard.db')
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()
logging.basicConfig(level=LOG_LEVEL, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger('privacyguard')

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

SCHEMA = '''
CREATE TABLE IF NOT EXISTS settings (
 guild_id INTEGER PRIMARY KEY, log_channel_id INTEGER, quarantine_role_id INTEGER,
 anti_spam INTEGER NOT NULL DEFAULT 1, anti_invite INTEGER NOT NULL DEFAULT 1,
 anti_raid INTEGER NOT NULL DEFAULT 1, verification INTEGER NOT NULL DEFAULT 0,
 lockdown INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS warnings (
 id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER NOT NULL,
 user_id INTEGER NOT NULL, moderator_id INTEGER NOT NULL, reason TEXT NOT NULL,
 created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS verified (
 guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
 PRIMARY KEY(guild_id,user_id)
);
'''

async def db():
    return await aiosqlite.connect(DB_PATH)

async def ensure_guild(guild_id: int):
    async with await db() as con:
        await con.execute('INSERT OR IGNORE INTO settings(guild_id) VALUES(?)', (guild_id,))
        await con.commit()

async def get_settings(guild_id: int):
    await ensure_guild(guild_id)
    async with await db() as con:
        cur = await con.execute('SELECT log_channel_id, quarantine_role_id, anti_spam, anti_invite, anti_raid, verification, lockdown FROM settings WHERE guild_id=?', (guild_id,))
        row = await cur.fetchone()
    return row

async def set_setting(guild_id: int, column: str, value):
    allowed = {'log_channel_id','quarantine_role_id','anti_spam','anti_invite','anti_raid','verification','lockdown'}
    if column not in allowed: raise ValueError('Unsupported setting')
    await ensure_guild(guild_id)
    async with await db() as con:
        await con.execute(f'UPDATE settings SET {column}=? WHERE guild_id=?', (value, guild_id))
        await con.commit()

async def log_event(guild: discord.Guild, message: str):
    row = await get_settings(guild.id)
    channel_id = row[0]
    if channel_id:
        channel = guild.get_channel(channel_id)
        if channel:
            try: await channel.send(message[:1900])
            except discord.HTTPException: pass

async def security_embed(title, description, color=discord.Color.blurple()):
    return discord.Embed(title=title, description=description, color=color, timestamp=discord.utils.utcnow())

message_buckets = defaultdict(deque)

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        log.info('Synced %s slash commands', len(synced))
    except Exception:
        log.exception('Command sync failed')
    log.info('PrivacyGuard online as %s', bot.user)

@bot.event
async def on_guild_join(guild):
    await ensure_guild(guild.id)

@bot.event
async def on_member_join(member: discord.Member):
    row = await get_settings(member.guild.id)
    _, _, _, _, anti_raid, verification, _ = row
    if anti_raid:
        # Alert staff about join bursts; never automatically ban based on a single join.
        now = time.time()
        bucket = message_buckets[(member.guild.id, 'joins')]
        bucket.append(now)
        while bucket and now - bucket[0] > 15: bucket.popleft()
        if len(bucket) >= 8:
            await log_event(member.guild, f'⚠️ **Possible join raid:** {len(bucket)} members joined within 15 seconds.')
    if verification:
        role_id = row[1]
        role = member.guild.get_role(role_id) if role_id else None
        if role:
            try: await member.add_roles(role, reason='PrivacyGuard verification pending')
            except discord.HTTPException: log.warning('Could not assign quarantine role in %s', member.guild.id)

INVITE_RE = re.compile(r'(?:https?://)?(?:www\.)?(?:discord\.gg|discord\.com/invite)/[A-Za-z0-9-]+', re.I)

@bot.event
async def on_message(message: discord.Message):
    if message.guild and not message.author.bot and isinstance(message.author, discord.Member):
        row = await get_settings(message.guild.id)
        _, _, anti_spam, anti_invite, _, verification, lockdown = row
        if lockdown and not message.author.guild_permissions.manage_guild:
            try: await message.delete()
            except discord.HTTPException: pass
            return
        if verification and row[1] and discord.utils.get(message.author.roles, id=row[1]):
            try: await message.delete()
            except discord.HTTPException: pass
            return
        if anti_invite and INVITE_RE.search(message.content):
            if not message.author.guild_permissions.manage_guild:
                try: await message.delete()
                except discord.HTTPException: pass
                await log_event(message.guild, f'🔗 Blocked a Discord invite from {message.author.mention} in {message.channel.mention}.')
                return
        if anti_spam and not message.author.guild_permissions.manage_messages:
            now = time.time(); key = (message.guild.id, message.author.id)
            bucket = message_buckets[key]; bucket.append(now)
            while bucket and now - bucket[0] > 7: bucket.popleft()
            if len(bucket) >= 6:
                try:
                    await message.delete()
                    await message.author.timeout(timedelta(seconds=30), reason='PrivacyGuard anti-spam')
                    await log_event(message.guild, f'🛡️ Timed out {message.author.mention} for suspected spam (30 seconds).')
                except discord.Forbidden:
                    await log_event(message.guild, '⚠️ Anti-spam detected activity but lacks permissions to act.')
                except discord.HTTPException: pass
                bucket.clear()
    await bot.process_commands(message)

@bot.tree.command(name='privacy_setup', description='Set the channel used for PrivacyGuard security alerts.')
@app_commands.checks.has_permissions(manage_guild=True)
@app_commands.describe(channel='Channel for security logs')
async def privacy_setup(interaction: discord.Interaction, channel: discord.TextChannel):
    await set_setting(interaction.guild_id, 'log_channel_id', channel.id)
    await interaction.response.send_message(f'🛡️ Security logs will be sent to {channel.mention}.', ephemeral=True)

@bot.tree.command(name='privacy_status', description='View PrivacyGuard protection settings.')
async def privacy_status(interaction: discord.Interaction):
    row = await get_settings(interaction.guild_id)
    names = ['Anti-spam','Anti-invite','Anti-raid alerts','Verification','Lockdown']
    vals = row[2:]
    desc = '\n'.join(f'**{n}:** {"ON" if v else "OFF"}' for n,v in zip(names, vals))
    await interaction.response.send_message(embed=await security_embed('PrivacyGuard status', desc), ephemeral=True)

@bot.tree.command(name='shield_toggle', description='Enable or disable a protection module.')
@app_commands.checks.has_permissions(manage_guild=True)
@app_commands.choices(module=[app_commands.Choice(name='Anti-spam',value='anti_spam'),app_commands.Choice(name='Anti-invite',value='anti_invite'),app_commands.Choice(name='Anti-raid alerts',value='anti_raid'),app_commands.Choice(name='Verification gate',value='verification')])
async def shield_toggle(interaction: discord.Interaction, module: app_commands.Choice[str], enabled: bool):
    await set_setting(interaction.guild_id, module.value, int(enabled))
    await interaction.response.send_message(f'{module.name} is now **{"ON" if enabled else "OFF"}**.', ephemeral=True)

@bot.tree.command(name='shield_verify_setup', description='Set a role to hold unverified members until they verify.')
@app_commands.checks.has_permissions(manage_roles=True)
async def shield_verify_setup(interaction: discord.Interaction, role: discord.Role):
    await set_setting(interaction.guild_id, 'quarantine_role_id', role.id)
    await set_setting(interaction.guild_id, 'verification', 1)
    await interaction.response.send_message(f'Verification gate enabled. New members will receive {role.mention}. Create a channel visible to that role with the verify panel.', ephemeral=True)

class VerifyView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label='I am human – Verify', style=discord.ButtonStyle.success, custom_id='privacyguard:verify')
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        row = await get_settings(interaction.guild_id)
        role_id = row[1]
        role = interaction.guild.get_role(role_id) if role_id else None
        if not role:
            await interaction.response.send_message('Verification role is not configured. Ask a moderator to run `/shield_verify_setup`.', ephemeral=True); return
        try:
            await interaction.user.remove_roles(role, reason='PrivacyGuard verification completed')
            async with await db() as con:
                await con.execute('INSERT OR IGNORE INTO verified(guild_id,user_id) VALUES(?,?)', (interaction.guild_id, interaction.user.id)); await con.commit()
            await interaction.response.send_message('✅ Verification complete. Welcome!', ephemeral=True)
            await log_event(interaction.guild, f'✅ {interaction.user.mention} completed verification.')
        except discord.Forbidden:
            await interaction.response.send_message('I cannot update your roles. Please contact a moderator.', ephemeral=True)

@bot.tree.command(name='shield_panel', description='Post the member verification panel in this channel.')
@app_commands.checks.has_permissions(manage_guild=True)
async def shield_panel(interaction: discord.Interaction):
    await interaction.response.send_message('Post the verification panel?', ephemeral=True)
    await interaction.followup.send(embed=await security_embed('Server verification', 'Press the button below to confirm you are a member of this server.'), view=VerifyView())

@bot.tree.command(name='shield_lockdown', description='Lock text channels against ordinary messages.')
@app_commands.checks.has_permissions(manage_channels=True)
async def shield_lockdown(interaction: discord.Interaction):
    await set_setting(interaction.guild_id, 'lockdown', 1)
    await interaction.response.send_message('🔒 PrivacyGuard lockdown enabled. New ordinary messages will be removed.', ephemeral=True)
    await log_event(interaction.guild, f'🔒 Lockdown enabled by {interaction.user.mention}.')

@bot.tree.command(name='privacy_unlock', description='Disable PrivacyGuard lockdown.')
@app_commands.checks.has_permissions(manage_channels=True)
async def privacy_unlock(interaction: discord.Interaction):
    await set_setting(interaction.guild_id, 'lockdown', 0)
    await interaction.response.send_message('🔓 PrivacyGuard lockdown disabled.', ephemeral=True)
    await log_event(interaction.guild, f'🔓 Lockdown disabled by {interaction.user.mention}.')

@bot.tree.command(name='shield_warn', description='Issue and record a warning.')
@app_commands.checks.has_permissions(moderate_members=True)
async def shield_warn(interaction: discord.Interaction, member: discord.Member, reason: str):
    async with await db() as con:
        await con.execute('INSERT INTO warnings(guild_id,user_id,moderator_id,reason,created_at) VALUES(?,?,?,?,?)', (interaction.guild_id, member.id, interaction.user.id, reason[:500], int(time.time())))
        await con.commit()
    await interaction.response.send_message(f'⚠️ {member.mention} has been warned. Reason: {reason[:500]}', ephemeral=True)
    await log_event(interaction.guild, f'⚠️ {member.mention} warned by {interaction.user.mention}: {reason[:500]}')

@bot.tree.command(name='shield_warnings', description='View recorded warnings for a member.')
@app_commands.checks.has_permissions(moderate_members=True)
async def shield_warnings(interaction: discord.Interaction, member: discord.Member):
    async with await db() as con:
        cur = await con.execute('SELECT moderator_id,reason,created_at FROM warnings WHERE guild_id=? AND user_id=? ORDER BY id DESC LIMIT 10', (interaction.guild_id, member.id))
        rows = await cur.fetchall()
    if not rows: desc = 'No recorded warnings.'
    else: desc = '\n'.join(f'• <t:{ts}:R> — <@{mod}>: {reason}' for mod,reason,ts in rows)
    await interaction.response.send_message(embed=await security_embed(f'Warnings: {member}', desc), ephemeral=True)

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        msg = 'You do not have permission to use this command.'
    else:
        log.exception('Slash command error', exc_info=error)
        msg = 'Something went wrong. Check that PrivacyGuard has the required permissions and try again.'
    try:
        if interaction.response.is_done(): await interaction.followup.send(msg, ephemeral=True)
        else: await interaction.response.send_message(msg, ephemeral=True)
    except discord.HTTPException: pass

async def main():
    if not TOKEN:
        raise RuntimeError('DISCORD_TOKEN is missing. Copy .env.example to .env and add your bot token.')
    async with await db() as con:
        await con.executescript(SCHEMA); await con.commit()
    bot.add_view(VerifyView())
    await bot.start(TOKEN)

if __name__ == '__main__':
    asyncio.run(main())

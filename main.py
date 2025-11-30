import discord
from discord import app_commands
import requests
import os
import json
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime

# ============================
# ENVIRONMENT SETUP
# ============================
if os.path.exists('.env'):
    load_dotenv()

JSONBIN_URL = os.getenv("JSONBIN_URL")
JSONBIN_API_KEY = os.getenv("JSONBIN_API_KEY")
BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", "0"))
ALLOWED_CHANNEL = int(os.getenv("ALLOWED_CHANNEL", "0"))

# Get owner IDs from environment variable (comma-separated)
OWNER_IDS = [int(id.strip()) for id in os.getenv("OWNER_IDS", "").split(",") if id.strip()]

# Validate required environment variables
required_vars = {
    "JSONBIN_URL": JSONBIN_URL,
    "JSONBIN_API_KEY": JSONBIN_API_KEY,
    "DISCORD_BOT_TOKEN": BOT_TOKEN,
    "OWNER_IDS": OWNER_IDS
}

missing_vars = [var for var, value in required_vars.items() if not value]
if missing_vars:
    raise Exception(f"Missing environment variables: {', '.join(missing_vars)}")

print(f"[INFO] Loaded {len(OWNER_IDS)} owner IDs: {OWNER_IDS}")

JSONBIN_HEADERS = {
    "Content-Type": "application/json",
    "X-Master-Key": JSONBIN_API_KEY,
    "X-Bin-Meta": "false"
}

WHITELIST_PAUSED = False

# ============================
# JSONBIN.IO FUNCTIONS
# ============================
def get_whitelist_data():
    """Fetch whitelist data from JSONBin.io"""
    try:
        response = requests.get(JSONBIN_URL, headers=JSONBIN_HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            # Ensure we always return an array
            if isinstance(data, list):
                return data
            else:
                return []
        else:
            print(f"Error fetching data: {response.status_code}")
            return []
    except Exception as e:
        print(f"Error fetching from JSONBin: {e}")
        return []

def update_whitelist_data(data):
    """Update whitelist data on JSONBin.io"""
    try:
        response = requests.put(JSONBIN_URL, headers=JSONBIN_HEADERS, json=data, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"Error updating JSONBin: {e}")
        return False

def get_ip_entry(ip):
    """Get specific IP entry from whitelist"""
    data = get_whitelist_data()
    for entry in data:
        if entry.get("ip") == ip:
            return entry
    return None

def add_ip_entry(ip, expiry, comment):
    """Add or update IP entry"""
    data = get_whitelist_data()
    
    # Check if IP already exists
    existing_index = -1
    for i, entry in enumerate(data):
        if entry.get("ip") == ip:
            existing_index = i
            break
    
    new_entry = {
        "ip": ip,
        "expiry": expiry,
        "comment": comment
    }
    
    if existing_index >= 0:
        # Update existing entry
        data[existing_index] = new_entry
    else:
        # Add new entry
        data.append(new_entry)
    
    return update_whitelist_data(data)

def remove_ip_entry(ip):
    """Remove IP entry"""
    data = get_whitelist_data()
    new_data = [entry for entry in data if entry.get("ip") != ip]
    
    if len(new_data) != len(data):
        return update_whitelist_data(new_data)
    return False

def get_all_ips():
    """Get all IP entries"""
    return get_whitelist_data()

# ============================
# ENHANCED LOGGING SYSTEM
# ============================
async def send_log(bot, action: str, ip: str, user: discord.User, expiry: str = None, comment: str = None):
    """Enhanced logging function with formatted messages"""
    if not LOG_CHANNEL_ID:
        return
        
    ch = bot.get_channel(LOG_CHANNEL_ID)
    if not ch:
        return

    # Get current timestamp
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Create formatted log message based on action type
    if action == "ADD":
        embed = discord.Embed(
            title="🟢 PROXY ADDED",
            color=0x00ff00,
            timestamp=datetime.now()
        )
        embed.add_field(name="IP Address", value=f"`{ip}`", inline=True)
        embed.add_field(name="Expiry", value=f"`{expiry}`", inline=True)
        embed.add_field(name="Comment", value=f"`{comment}`", inline=True)
        embed.add_field(name="Added By", value=f"`{user.name}`\n(`{user.id}`)", inline=True)
        embed.add_field(name="Timestamp", value=f"`{current_time}`", inline=True)
        embed.set_footer(text="Proxy Whitelist System")
        
    elif action == "REMOVE":
        embed = discord.Embed(
            title="🔴 PROXY REMOVED",
            color=0xff0000,
            timestamp=datetime.now()
        )
        embed.add_field(name="IP Address", value=f"`{ip}`", inline=True)
        embed.add_field(name="Removed By", value=f"`{user.name}`\n(`{user.id}`)", inline=True)
        embed.add_field(name="Timestamp", value=f"`{current_time}`", inline=True)
        embed.set_footer(text="Proxy Whitelist System")
        
    elif action == "PAUSE":
        embed = discord.Embed(
            title="⏸️ SYSTEM PAUSED",
            color=0xffff00,
            timestamp=datetime.now()
        )
        embed.add_field(name="Action By", value=f"`{user.name}`\n(`{user.id}`)", inline=True)
        embed.add_field(name="Timestamp", value=f"`{current_time}`", inline=True)
        embed.set_footer(text="Proxy Whitelist System")
        
    elif action == "RESUME":
        embed = discord.Embed(
            title="▶️ SYSTEM RESUMED",
            color=0x00ff00,
            timestamp=datetime.now()
        )
        embed.add_field(name="Action By", value=f"`{user.name}`\n(`{user.id}`)", inline=True)
        embed.add_field(name="Timestamp", value=f"`{current_time}`", inline=True)
        embed.set_footer(text="Proxy Whitelist System")
    
    await ch.send(embed=embed)

async def send_simple_log(bot, message: str):
    """Simple text-based log for non-IP actions"""
    if not LOG_CHANNEL_ID:
        return
        
    ch = bot.get_channel(LOG_CHANNEL_ID)
    if ch:
        await ch.send(f"`{datetime.now().strftime('%H:%M:%S')}` {message}")

# ============================
# PERMISSION CHECK FUNCTIONS
# ============================
def is_owner(user_id: int) -> bool:
    """Check if user is an owner"""
    return user_id in OWNER_IDS

def owner_only():
    """Decorator to check if user is an owner"""
    async def predicate(interaction: discord.Interaction) -> bool:
        if not is_owner(interaction.user.id):
            await interaction.response.send_message(
                "❌ Only **bot owners** can use this command.",
                ephemeral=True
            )
            return False
        return True
    return app_commands.check(predicate)

# ============================
# IP VALIDATION
# ============================
def is_valid_ip(ip: str) -> bool:
    """Validate IP address format"""
    try:
        parts = ip.split('.')
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdigit():
                return False
            num = int(part)
            if num < 0 or num > 255:
                return False
        return True
    except:
        return False

# ============================
# DATE VALIDATION
# ============================
def is_valid_date(year: int, month: int, day: int) -> bool:
    """Validate date"""
    try:
        datetime(year, month, day)
        return True
    except ValueError:
        return False

# ============================
# CHANNEL CHECK
# ============================
def channel_only():
    async def predicate(interaction):
        if interaction.channel_id != ALLOWED_CHANNEL:
            await interaction.response.send_message(
                "❌ You can only use commands in the assigned whitelist channel.",
                ephemeral=True
            )
            return False
        return True
    return app_commands.check(predicate)

# ============================
# PAUSE CHECK
# ============================
def pause_check():
    async def predicate(interaction):
        if WHITELIST_PAUSED:
            await interaction.response.send_message(
                "⚠️ Whitelist system is currently **PAUSED**.",
                ephemeral=True
            )
            return False
        return True
    return app_commands.check(predicate)

# ============================
# FORMAT DATE
# ============================
def format_box_date(raw):
    try:
        y, m, d = raw.split("-")
        return f"{d} - {m} - {y}"
    except:
        return raw

# ============================
# BOT CLASS
# ============================
class MyBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def on_ready(self):
        print(f"[READY] Logged in as {self.user}")
        print(f"[INFO] Bot owned by {len(OWNER_IDS)} users: {OWNER_IDS}")
        try:
            cmds = await self.tree.sync()
            print(f"Synced {len(cmds)} commands.")
            # Send startup log
            await send_simple_log(self, "🟢 **Proxy Whitelist Bot Started Successfully**")
        except Exception as e:
            print(f"Error syncing commands: {e}")

    async def setup_hook(self):
        print("[SETUP] Bot is starting up...")

bot = MyBot()

# ============================
# /help (PUBLIC)
# ============================
@bot.tree.command(name="help", description="Show all bot commands")
@channel_only()
async def help_cmd(interaction: discord.Interaction):
    # Show owner info to owners
    owner_info = ""
    if is_owner(interaction.user.id):
        owner_info = f"\n👑 **You are an owner** (ID: {interaction.user.id})"
    
    text = (
        "**📘 Proxy Whitelist Bot Commands**\n\n"
        "🔵 Public:\n"
        "`/help`\n"
        "`/checkip <IP>`\n"
        "`/viewip <IP>`\n"
        "`/listips`\n"
        "`/addip <IP> <year> <month> <day> <comment>`\n\n"
        "🟣 Owner Only:\n"
        "`/removeip <IP>`\n"
        "`/pause`\n"
        "`/resume`\n"
        f"{owner_info}"
    )
    await interaction.response.send_message(text)

# ============================
# /checkIP (PUBLIC)
# ============================
@bot.tree.command(name="checkip", description="Check IP in JSON format")
@channel_only()
async def checkip(interaction: discord.Interaction, ip: str):
    try:
        entry = get_ip_entry(ip)
        if not entry:
            await interaction.response.send_message("IP not found.")
            return

        formatted = [{
            "ip": entry["ip"],
            "expiry_date": entry["expiry"],
            "comment": entry["comment"]
        }]

        await interaction.response.send_message(
            f"```json\n{json.dumps(formatted, indent=2)}\n```"
        )
    except Exception as e:
        await interaction.response.send_message("❌ Database connection error.")
        return

# ============================
# /viewIP (PUBLIC)
# ============================
@bot.tree.command(name="viewip", description="IP box view")
@channel_only()
async def viewip(interaction: discord.Interaction, ip: str):
    try:
        entry = get_ip_entry(ip)
        if not entry:
            await interaction.response.send_message("IP not found.")
            return

        pretty = format_box_date(entry["expiry"])

        box = (
            "```\n"
            "🌐 PROXY WHITELIST ENTRY\n"
            "──────────────────────────\n"
            f"IP:        {entry['ip']}\n"
            f"Expiry:    {pretty}\n"
            f"Comment:   {entry['comment']}\n"
            "```"
        )
        await interaction.response.send_message(box)
    except Exception as e:
        await interaction.response.send_message("❌ Database connection error.")
        return

# ============================
# /listIPs (PUBLIC)
# ============================
@bot.tree.command(name="listips", description="List all IPs")
@channel_only()
async def listips(interaction: discord.Interaction):
    try:
        data = get_all_ips()
        formatted = [{
            "ip": entry["ip"],
            "expiry_date": entry["expiry"],
            "comment": entry["comment"]
        } for entry in data]

        await interaction.response.send_message(
            f"```json\n{json.dumps(formatted, indent=2)}\n```"
        )
    except Exception as e:
        await interaction.response.send_message("❌ Database connection error.")
        return

# ============================
# /addIP (PUBLIC) - ADD IP TO WHITELIST
# ============================
@bot.tree.command(name="addip", description="Add an IP to proxy whitelist")
@channel_only()
@pause_check()
async def addip(
    interaction: discord.Interaction,
    ip: str,
    year: int,
    month: int,
    day: int,
    comment: str
):
    # Validate IP format
    if not is_valid_ip(ip):
        await interaction.response.send_message("❌ Invalid IP address format. Use format: XXX.XXX.XXX.XXX", ephemeral=True)
        return

    # Validate date
    if not is_valid_date(year, month, day):
        await interaction.response.send_message("❌ Invalid date provided.", ephemeral=True)
        return

    expiry = f"{year:04d}-{month:02d}-{day:02d}"
    
    try:
        # Check if IP already exists
        existing_entry = get_ip_entry(ip)
        
        if existing_entry:
            action = "updated"
        else:
            action = "added"
        
        # Add/update IP
        success = add_ip_entry(ip, expiry, comment)
        
        if success:
            # Send simple confirmation message ONLY to the user who added (ephemeral)
            if action == "added":
                await interaction.response.send_message(f"🟢 IP **{ip}** added.", ephemeral=True)
            else:
                await interaction.response.send_message(f"🟡 IP **{ip}** updated.", ephemeral=True)
            
            # Send detailed log to log channel (visible to everyone in log channel)
            await send_log(bot, "ADD", ip, interaction.user, expiry, comment)
        else:
            await interaction.response.send_message("❌ Error saving IP to database.", ephemeral=True)
            
    except Exception as e:
        await interaction.response.send_message("❌ Database connection error.", ephemeral=True)
        return

# ============================
# /removeIP (OWNER ONLY)
# ============================
@bot.tree.command(name="removeip", description="Remove an IP from whitelist")
@channel_only()
@owner_only()
@pause_check()
async def removeip(interaction: discord.Interaction, ip: str):
    try:
        success = remove_ip_entry(ip)
        
        if success:
            # Send confirmation only to the user who removed
            await interaction.response.send_message(f"🔴 IP **{ip}** removed.", ephemeral=True)
            # Send log to log channel
            await send_log(bot, "REMOVE", ip, interaction.user)
        else:
            await interaction.response.send_message("❌ IP not found or error removing.", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message("❌ Database connection error.", ephemeral=True)
        return

# ============================
# /pause (OWNER ONLY)
# ============================
@bot.tree.command(name="pause", description="Pause whitelist")
@channel_only()
@owner_only()
async def pause(interaction: discord.Interaction):
    global WHITELIST_PAUSED
    WHITELIST_PAUSED = True
    
    # Send confirmation only to the user
    await interaction.response.send_message("⏸️ Whitelist PAUSED.", ephemeral=True)
    # Send log to log channel
    await send_log(bot, "PAUSE", "", interaction.user)

# ============================
# /resume (OWNER ONLY)
# ============================
@bot.tree.command(name="resume", description="Resume whitelist")
@channel_only()
@owner_only()
async def resume(interaction: discord.Interaction):
    global WHITELIST_PAUSED
    WHITELIST_PAUSED = False
    
    # Send confirmation only to the user
    await interaction.response.send_message("▶️ Whitelist RESUMED.", ephemeral=True)
    # Send log to log channel
    await send_log(bot, "RESUME", "", interaction.user)

# ============================
# RUN BOT
# ============================
if __name__ == "__main__":
    bot.run(BOT_TOKEN)

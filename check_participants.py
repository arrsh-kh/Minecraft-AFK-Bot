import time
import json
import os
import asyncio
import discord
from discord.ext import commands, tasks
from mcstatus import JavaServer


# --- Load Configuration ---
def load_config(filename):
    with open(filename, "r") as file:
        return json.load(file)


config = load_config("config.json")
REQUIRED_PLAYERS = config.get("botUsernames", [])
SERVER_ADDRESS = f"{config['serverHost']}:{config['serverPort']}"
DIR = "/home/arrsh/Minecraft-AFK-Bot"
CMD = ["node", "bot.js"]

DATA_FILE = "discord_data.json"


# --- Load/Save Discord Data ---
def load_discord_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    return {}


def save_discord_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


# --- Async Process Manager ---
class AsyncProcessManager:
    def __init__(self):
        self.process = None

    async def start_programs(self):
        print("🚀 Starting Node.js application...")
        try:
            self.process = await asyncio.create_subprocess_exec(*CMD, cwd=DIR)
        except Exception as e:
            print(f"❌ Failed to start program: {e}")

    async def stop_programs(self):
        print("🛑 Stopping process...")
        if self.process and self.process.returncode is None:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), timeout=5.0)
            except asyncio.TimeoutError:
                self.process.kill()

    async def restart_programs(self, reason):
        print(f"🔄 Restarting: {reason}")
        await self.stop_programs()
        await self.start_programs()


# --- Discord Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Global State
process_manager = AsyncProcessManager()
server_was_online = False
failed_ping_count = 0
bot_launch_time = 0


@bot.event
async def on_ready():
    print(f"🎮 Discord Bot logged in as {bot.user}")
    monitor_server.start()


@bot.command()
@commands.has_permissions(administrator=True)
async def setchannel(ctx):
    data = load_discord_data()
    guild_id = str(ctx.guild.id)

    if guild_id not in data:
        data[guild_id] = {}

    data[guild_id]["channel_id"] = ctx.channel.id
    data[guild_id]["message_id"] = None
    save_discord_data(data)

    await ctx.send(
        "✅ Dashboard locked to this channel! I will generate the status message shortly."
    )


@tasks.loop(seconds=60)
async def monitor_server():
    global server_was_online, failed_ping_count, bot_launch_time

    server = JavaServer.lookup(SERVER_ADDRESS)
    discord_data = load_discord_data()

    try:
        status = await server.async_status()

        # --- Catch Aternos Fake Proxy ---
        if status.version.protocol == -1 or status.players.max == 0:
            raise Exception(
                "Aternos standby proxy detected (Server is actually offline)"
            )

        failed_ping_count = 0

        online_names = []
        if status.players.sample:
            online_names = [p.name for p in status.players.sample]

        print(f"Online: {online_names}")

        # Construct the unified text for ONLINE state
        player_list = (
            ", ".join(online_names) if online_names else "No one (except the bots!)"
        )
        dashboard_text = f"🟢 **Current Status:** ONLINE\n📊 **Current Players ({status.players.online}/{status.players.max}):** `{player_list}`"

        if not server_was_online:
            server_was_online = True
            bot_launch_time = time.time()
            await process_manager.start_programs()

        # Update the Discord message every minute while online
        await update_status_message(discord_data, dashboard_text)

        # GRACE PERIOD: Wait 60 seconds after launch before checking for missing bots
        if time.time() - bot_launch_time > 60:
            missing_bots = [
                name for name in REQUIRED_PLAYERS if name not in online_names
            ]
            if missing_bots:
                reason = f"Bots missing: {', '.join(missing_bots)}"
                bot_launch_time = time.time()
                await process_manager.restart_programs(reason)
            else:
                print("✅ All bots are safely online.")
        else:
            print("⏳ In grace period: waiting for bots to fully connect...")

    except Exception as e:
        print(f"⚠️ Ping failed: {e}")
        failed_ping_count += 1

        # STRIKE 3: Declare offline
        if failed_ping_count >= 3:
            # Construct the unified text for OFFLINE state
            dashboard_text = "🔴 **Current Status:** OFFLINE\n📊 **Current Players:** `Server Offline`"
            await update_status_message(discord_data, dashboard_text)

            if server_was_online:
                server_was_online = False
                await process_manager.stop_programs()
                failed_ping_count = 0


async def update_status_message(discord_data, content):
    """Edits the single dashboard message, or creates one if it's missing."""
    data_changed = False

    for guild_id, info in discord_data.items():
        channel = bot.get_channel(info.get("channel_id"))
        if not channel:
            continue

        message_id = info.get("message_id")
        message_sent_or_edited = False

        if message_id:
            try:
                msg = await channel.fetch_message(message_id)
                # Only edit if the text actually changed (saves API limits)
                if msg.content != content:
                    await msg.edit(content=content)
                message_sent_or_edited = True
            except discord.NotFound:
                pass
            except Exception as e:
                print(f"Could not edit message in {guild_id}: {e}")

        if not message_sent_or_edited:
            try:
                msg = await channel.send(content)
                discord_data[guild_id]["message_id"] = msg.id
                data_changed = True
            except Exception as e:
                print(f"Could not send dashboard to {guild_id}: {e}")

    if data_changed:
        save_discord_data(discord_data)


if __name__ == "__main__":
    bot.run(config["discordToken"])

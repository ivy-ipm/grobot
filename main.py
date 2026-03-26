import discord
from discord.ext import commands
import json
import os
from datetime import datetime

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

if not os.path.exists("playtests.json"):
    data = {
        "playtests":[
            {"name":"Playtest 1","start":"2026-03-28T14:00:00","end":"2026-03-28T18:00:00"},
            {"name":"Playtest 2","start":"2026-03-29T14:00:00","end":"2026-03-29T18:00:00"}
        ]
    }
    with open("playtests.json","w") as f:
        json.dump(data,f)

with open("playtests.json","r") as f:
    playtest_data = json.load(f)

def save_data():
    with open("playtests.json","w") as f:
        json.dump(playtest_data,f)

@bot.event
async def on_ready():
    print(f"{bot.user} is online.")

@bot.command()
async def playtests(ctx):
    now = datetime.utcnow()
    msg = ""
    for pt in playtest_data["playtests"]:
        start = datetime.fromisoformat(pt["start"])
        end = datetime.fromisoformat(pt["end"])
        status = "ACTIVE" if start <= now <= end else "INACTIVE"
        msg += f"{pt['name']}: {status}\nStart: {start.strftime('%Y-%m-%d %H:%M EST')} | End: {end.strftime('%Y-%m-%d %H:%M EST')}\n\n"
    await ctx.send(f"```\n{msg}```")

@bot.command()
async def admin_ui_code(ctx):
    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel
    dm_channel = await ctx.author.create_dm()
    await dm_channel.send("Enter admin code:")
    try:
        code_msg = await bot.wait_for("message", check=check, timeout=60)
    except:
        return
    if code_msg.content.strip() != "5293":
        await dm_channel.send("Incorrect admin code")
        return
    await dm_channel.send(f"Admin UI Active. Current Playtests:\n{json.dumps(playtest_data, indent=2)}\n\nUse bot commands to add, edit, or toggle playtests.")

@bot.command()
async def add_playtest(ctx, name, start, end):
    playtest_data["playtests"].append({"name":name,"start":start,"end":end})
    save_data()
    await ctx.send(f"Playtest '{name}' added.")

@bot.command()
async def toggle_playtest(ctx, name):
    now = datetime.utcnow()
    for pt in playtest_data["playtests"]:
        if pt["name"].lower() == name.lower():
            start = datetime.fromisoformat(pt["start"])
            end = datetime.fromisoformat(pt["end"])
            if start <= now <= end:
                pt["start"] = (now.replace(hour=now.hour-1)).isoformat()
                pt["end"] = (now.replace(hour=now.hour-1)).isoformat()
                save_data()
                await ctx.send(f"{name} set to INACTIVE")
                return
            else:
                pt["start"] = (now.replace(hour=now.hour-0)).isoformat()
                pt["end"] = (now.replace(hour=now.hour+4)).isoformat()
                save_data()
                await ctx.send(f"{name} set to ACTIVE")
                return
    await ctx.send(f"No playtest named '{name}' found.")

bot.run(os.environ["TOKEN"])
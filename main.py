import discord
from discord.ext import commands
from pymongo import MongoClient
import random, string

# ================== CONFIG ==================
TOKEN = "MTQzNzQ2NDA4NTQ1NjM1OTQ0NQ.GRUqXJ.fQGXiK2lx4LlVCSSxil77vp3YqQJgkNcU7z9k4"
OWNER_ID = 1376852137010528268
MONGO_URI = "mongodb+srv://silenceidkhmn_db_user:Silencehumittar67@cluster0.awrtyyt.mongodb.net/all_in_one_bot"

STATUS_TEXT = "Made by Daddy Silence 🔥"
TICKET_CATEGORY = "BUYING"

# ================== BOT SETUP ==================
intents = discord.Intents.all()
bot = commands.Bot(
    command_prefix="?",
    intents=intents,
    help_command=None
)

# ================== DATABASE ==================
mongo = MongoClient(MONGO_URI)
db = mongo["all_in_one_bot"]
admins = db["admins"]
mm_db = db["mm"]

# ================== DATA ==================
UPI = {
    "Silence": "prince.gareeb.hai@fam",
    "Munda": "parrygarg12@okaxis"
}

CRYPTO = {
    "BTC": "Soon",
    "ETH": "soon",
    "USDT": "soon"
}

# ================== HELPERS ==================
def is_admin(uid):
    return uid == OWNER_ID or admins.find_one({"user": uid})

def gen_id(prefix):
    return prefix + "".join(random.choices(string.digits, k=6))

async def get_ticket_category(guild):
    for c in guild.categories:
        if c.name == TICKET_CATEGORY:
            return c
    return await guild.create_category(TICKET_CATEGORY)

# ================== READY ==================
@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Game(name=STATUS_TEXT))
    print(f"✅ Logged in as {bot.user}")

# ================== HELP ==================
@bot.command()
async def help(ctx):
    desc = (
        "**ADMIN**\n"
        "?admin add @user\n"
        "?admin remove @user\n\n"

        "**PAYMENT**\n"
        "?qr S/D <amount>\n"
        "?crypto BTC/ETH/USDT\n\n"

        "**TICKET**\n"
        "?ticket\n"
        "?close\n\n"

        "**MM SYSTEM**\n"
        "?mmstart @buyer @seller\n"
        "?mmamount <amount>\n"
        "?mmrelease\n"
        "?mmcancel\n"
    )

    embed = discord.Embed(
        title="🤖 Bot Commands",
        description=desc,
        color=0x2ecc71
    )
    embed.set_footer(text=STATUS_TEXT)
    await ctx.send(embed=embed)

# ================== ADMIN ==================
@bot.command()
async def admin(ctx, action, user: discord.Member):
    if ctx.author.id != OWNER_ID:
        return await ctx.send("❌ Only owner can manage admins")

    if action == "add":
        admins.update_one({"user": user.id}, {"$set": {"user": user.id}}, upsert=True)
        await ctx.send(f"✅ {user.mention} added as bot admin")

    elif action == "remove":
        admins.delete_one({"user": user.id})
        await ctx.send(f"❌ {user.mention} removed from bot admin")

# ================== UPI QR ==================
@bot.command()
async def qr(ctx, key, amount=None):
    if key not in UPI:
        return await ctx.send("❌ Use S or D")

    upi = UPI[key]
    data = f"upi://pay?pa={upi}&pn=Payment"
    if amount:
        data += f"&am={amount}&cu=INR"

    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={data}"

    embed = discord.Embed(title="📲 Scan & Pay", color=0x00ff99)
    embed.add_field(name="UPI", value=upi)
    if amount:
        embed.add_field(name="Amount", value=f"₹{amount}")
    embed.set_image(url=qr_url)
    await ctx.send(embed=embed)

# ================== CRYPTO ==================
@bot.command()
async def crypto(ctx, coin):
    coin = coin.upper()
    if coin not in CRYPTO:
        return await ctx.send("❌ BTC / ETH / USDT only")

    embed = discord.Embed(title=f"🪙 {coin} Payment", color=0xf1c40f)
    embed.add_field(name="Address", value=CRYPTO[coin])
    await ctx.send(embed=embed)

# ================== TICKET ==================
@bot.command()
async def ticket(ctx):
    cat = await get_ticket_category(ctx.guild)
    ch = await ctx.guild.create_text_channel(
        f"ticket-{ctx.author.name}",
        category=cat
    )
    await ch.send(f"{ctx.author.mention} ticket opened")
    await ctx.send("✅ Ticket created")

@bot.command()
async def close(ctx):
    await ctx.channel.delete()

# ================== MM ==================
@bot.command()
async def mmstart(ctx, buyer: discord.Member, seller: discord.Member):
    deal = gen_id("MM")
    mm_db.insert_one({
        "deal": deal,
        "buyer": buyer.id,
        "seller": seller.id,
        "channel": ctx.channel.id
    })
    await ctx.send(f"🔐 MM started | Deal ID: `{deal}`")

@bot.command()
async def mmamount(ctx, amount):
    await ctx.send(f"💰 Amount set: ₹{amount}")

@bot.command()
async def say(ctx, *, message: str):
    if not is_admin(ctx.author.id):
        return await ctx.send("❌ You are not allowed to use this command")

    color = random.randint(0x000000, 0xFFFFFF)

    embed = discord.Embed(
        description=message,
        color=color
    )
    embed.set_footer(text="Made by Daddy Silence 🔥")

    await ctx.message.delete()
    await ctx.send(embed=embed)

@bot.command()
async def mmrelease(ctx):
    await ctx.send("✅ Funds released")

@bot.command()
async def mmcancel(ctx):
    await ctx.send("❌ Deal cancelled")

# ================== RUN ==================
bot.run(TOKEN)
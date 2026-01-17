import discord
from discord.ext import commands , tasks
from discord import app_commands
from datetime import datetime
import random
import requests
import time


# token config
TOKEN = "YOUR_BOT_TOKEN"

# intents
intents = discord.Intents.default()
client = commands.Bot(command_prefix="!",intents=intents)

client.start_time = time.time()


# on ready event
@client.event
async def on_ready():
    synced = await client.tree.sync()
    print(f"Connected As {client.user}")
    update_status.start()

@tasks.loop(seconds=60)  # updates every 60 seconds
async def update_status():
    total_members = sum(guild.member_count for guild in client.guilds)
    total_guilds = len(client.guilds)

    activity = discord.Game(
        name=f"Helping {total_members} Members In {total_guilds} Server"
    )

    await client.change_presence(
        status=discord.Status.dnd,   # Do Not Disturb
        activity=activity
    )

# Slash Command (/quran)
@client.tree.command(name="english-quran",description="Send a verse from Qur'an In English .")
@app_commands.describe(surah="Surah From (1-114)",ayah="Ayah Number")
async def quran(interaction: discord.Interaction , surah: int , ayah: int):
    main_url = f"https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/en.hilali"
    response = requests.get(main_url)
    if response.status_code == 200:
        data = response.json()
        key = data["data"]["text"]
        embedy = discord.Embed(
            title=f"English Surah {surah} , Verse {ayah}",
            description=key ,
            color=discord.Color.red()
        )
        embedy.set_footer(text="Translation: Hilali & Khan | 1/1 | /help")
        await interaction.response.send_message(embed=embedy)
    else:
        await interaction.response.send_message("Couldn't Retrieve . Error 404 has Occured .")
# invite slash command

@client.tree.command(name="invite",description="Invite the bot in your server .")
async def invite(interaction: discord.Interaction):
    embed1 = discord.Embed(
        title="Invite Link!",
        description="https://discord.com/oauth2/authorize?client_id=1459232981209059579",
        color=discord.Color.blue()
    )
    embed1.set_footer(text="Invite Link | Try /help for more!")
    await interaction.response.send_message(embed=embed1)

# aquran slash command

@client.tree.command(name="aquran",description="Send a verse from Qur'an In Arabic .")
@app_commands.describe(surah="Enter The Surah Number (1-114)",ayah="Enter The Ayah Number" )
async def quran(interaction: discord.Interaction , surah: int , ayah: int):
    url = f"https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/en.abdelhaleem"
    r = requests.get(url)
    if r.status_code == 200:
        data = r.json()
        data_data = data["data"]["text"]
        embed = discord.Embed(
            title=f"Arabic for Surah {surah} , Verse {ayah}",
            description=data_data,
            color=discord.Color.purple()
        )
        embed.set_footer(text="Arabic Quran | 1/1 | /help")
        await interaction.response.send_message(embed=embed)
    else:
        await interaction.response.send_message("ERROR 404 HAS OCCURED , UNABLE TO SEND API REQUEST .")

# rquran slash command
TOTAL_AYAHS = 6236

@client.tree.command(name="rquran", description="Send a random verse from Qur'an .")
async def rquran(interaction: discord.Interaction):

    random_ayah = random.randint(1, TOTAL_AYAHS)

    url = f"https://api.alquran.cloud/v1/ayah/{random_ayah}/editions/quran-simple,en.hilali"
    response = requests.get(url).json()

    try:
        arabic = response["data"][0]["text"]
        english = response["data"][1]["text"]
        surah = response["data"][0]["surah"]["englishName"]
        ayah_number = response["data"][0]["numberInSurah"]
    except:
        return await interaction.response.send_message("Failed to fetch verse. Try again.")

    embed = discord.Embed(
        title=f"{surah} • Ayah {ayah_number}",
        description=f"**Arabic:**\n{arabic}\n\n**English:**\n{english}",
        color=discord.Color.green()
    )
    embed.set_footer(text="Translation: Muhammad Hilal")

    await interaction.response.send_message(embed=embed)

# get todays hijri date slash command
@client.tree.command(name="get_todays_hijri_date",description="Get today's hijri date .")
async def hijri_date(interaction: discord.Interaction):
    today = datetime.now().strftime("%d-%m-%Y")
    url = f"https://api.aladhan.com/v1/gToH?date={today}"
    r = requests.get(url).json()
    day = r["data"]["hijri"]["day"]
    month = r["data"]["hijri"]["month"]["en"]
    year = r["data"]["hijri"]["year"]

    embed8 = discord.Embed(
        title="Today's Hijri Date!",
        description=f"**Hijri Date**: {day} , {month} , {year} AH",
        color=discord.Color.dark_gold()
    )
    embed8.set_footer(text="Source: Al-Adhan.com")
    await interaction.response.send_message(embed=embed8)

# help slash command
@client.tree.command(name="help",description="Show available commands .")
async def help(interaction: discord.Interaction):
    embed2 = discord.Embed(
        title="Available Commands!",
        color=discord.Color.dark_gray()
    )
    embed2.add_field(name="Developer : ",value="@raiyan_.islam._", inline=False)
    embed2.add_field(name="Support : ",value="https://discord.gg/MshJR4KyZP", inline=False)
    embed2.add_field(name="/quran : ",value="Send a verse in English .", inline=False)
    embed2.add_field(name="/aquran : ",value="Send a verse in Arabic", inline=False)
    embed2.add_field(name="/invite : ",value="Get the Invite link of the Bot", inline=False)
    embed2.add_field(name="/rquran : ",value="Send a random verse from Quran", inline=False)
    embed2.add_field(name="/get_todays_hijri_date : ",value="Get todays hijri date ", inline=False)
    embed2.add_field(name="/mirror_message : ",value="Mirror a message to maintain segregation .", inline=False)
    embed2.add_field(name="/ping : ",value="Show Bot Uptime & API Latency .", inline=False)
    embed2.add_field(name="/rdua : ",value="Get A Random Arabic Dua'ah .", inline=False)
    embed2.set_footer(text="By: MuslimBot | Created On 10 Jan , 2026")
    await interaction.response.send_message(embed=embed2)

# Mirroring message slash command
@client.tree.command(name="mirror_message",description="Mirror a message to maintain segregation .")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(message="Enter The Message",channel="Select A Channel")
async def mirror(interaction: discord.Interaction , message: str , channel: discord.TextChannel):
    await channel.send(message)

    await interaction.response.send_message(f"Message Mirrored In {channel.mention} .",ephemeral=True)

# Ping Slash command
@client.tree.command(name="ping", description="Shows bot Api latency and Uptime .")
async def ping(interaction: discord.Interaction):
    # Real API latency
    latency_ms = round(client.latency * 1000)

    # Uptime calculation
    uptime_seconds = int(time.time() - client.start_time)
    hours, remainder = divmod(uptime_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    embed = discord.Embed(
        title="🏓 Pong!",
        color=discord.Color.green()
    )
    embed.add_field(name="API Latency", value=f"`{latency_ms} ms`", inline=False)
    embed.add_field(
        name="Uptime",
        value=f"`{hours}h {minutes}m {seconds}s`",
        inline=False
    )

    await interaction.response.send_message(embed=embed)

# /rdua slash command
dua = [
    ' اللَّهُمَّ أَنْتَ رَبِّيْ لَا إِلٰهَ إِلَّا أَنْتَ، خَلَقْتَنِيْ وَأَنَا عَبْدُكَ، وَأَنَا عَلَىٰ عَهْدِكَ وَوَعْدِكَ مَا اسْتَطَعْتُ، أَعُوْذُ بِكَ مِنْ شَرِّ مَا صَنَعْتُ، أَبُوْءُ لَكَ بِنِعْمَتِكَ عَلَيَّ وَأَبُوْءُ بِذَنْبِيْ، فَاغْفِرْ لِيْ فَإِنَّهُ لَا يَغْفِرُ الذُّنُوْبَ إِلَّا أَنْتَ',
    'رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ',
    'اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا، وَرِزْقًا طَيِّبًا، وَعَمَلًا مُتَقَبَّلًا',
    'رَبِّ زِدْنِي عِلْمًا',
    'اللَّهُمَّ لَا سَهْلَ إِلَّا مَا جَعَلْتَهُ سَهْلًا',
    'رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا',
    'رَبَّنَا تَقَبَّلۡ مِنَّآۖ إِنَّكَ أَنتَ ٱلسَّمِيعُ ٱلۡعَلِيمُ',
    'رَبَّنَآ أَفۡرِغۡ عَلَيۡنَا صَبۡرٗا وَثَبِّتۡ أَقۡدَامَنَا وَٱنصُرۡنَا عَلَى ٱلۡقَوۡمِ ٱلۡكَٰفِرِينَ',
    'رَبَّنَا وَلَا تَحۡمِلۡ عَلَيۡنَآ إِصۡرٗا كَمَا حَمَلۡتَهُۥ عَلَى ٱلَّذِينَ مِن قَبۡلِنَاۚ',
    'رَبَّنَا ٱغْفِرْ لَنَا ذُنُوبَنَا وَإِسْرَافَنَا فِىٓ أَمْرِنَا وَثَبِّتْ أَقْدَامَنَا وَٱنصُرْنَا عَلَى ٱلْقَوْمِ ٱلْكَٰفِرِينَ'

]

@client.tree.command(name="rdua",description="Get a random Arabic Dua .")
async def rdua(interaction: discord.Interaction):
    show = random.choice(dua)
    msg = discord.Embed(
        title="🤲 Random Arabic Dua'ah",
        description=f"{show}",
        color=discord.Color.purple()
    )
    msg.set_footer(text="Arabic Supplication From Quran & Hadith | /help")
    await interaction.response.send_message(embed=msg)


# running the bot
client.run(TOKEN)
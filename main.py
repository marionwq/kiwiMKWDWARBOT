import discord
from discord import app_commands
from typing import Literal, Optional
from discord.ext import commands
from flask import Flask, send_file, request, make_response
import os
from dotenv import load_dotenv
import re
import json
import io
import matplotlib
import time
import firebase_admin
from firebase_admin import credentials
from firebase_admin import db
import sqlite3
import math
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import threading
import asyncio
import traceback

app = Flask(__name__)
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=commands.when_mentioned, intents=intents)

@bot.event
async def setup_hook():
    await bot.tree.sync()

ERROR_CHANNEL_ID = 1412586731026251826  
overlay_cache = {}
matplotlib.rcParams["text.usetex"] = False
matplotlib.rcParams["mathtext.default"] = "regular"
matplotlib.rcParams["axes.unicode_minus"] = False
war_states = {}
summary_messages = {}
public_url = "https://marionwq.github.io/kiwi-overlay"
EMBED_COLOR = discord.Color.from_rgb(46, 79, 47)

cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://kiwi-overlay-default-rtdb.europe-west1.firebasedatabase.app/'
})

track_names = {
    "RPB": "Peach Beach (GCN) - rPB",
    "PB": "Peach Beach (GCN) - rPB",
    "SSS": "Salty Salty Speedway - SSS",
    "RR": "Rainbow Road - RR",
    "RMC": "Mario Circuit (SNES) - rMC",
    "MC": "Mario Circuit (SNES) - rMC",
    "AH": "Acorn Heights - AH",
    "BC": "Bowser's Castle - BC",
    "RTF": "Toad's Factory (Wii) - rTF",
    "TF": "Toad's Factory (Wii) - rTF",
    "RCM": "Choco Mountain (N64) - rCM",
    "CM": "Choco Mountain (N64) - rCM",
    "RMMM": "Moo Moo Meadows (Wii) - rMMM",
    "MMM": "Moo Moo Meadows (Wii) - rMMM",
    "DBB": "Dry Bones Burnout - DBB",
    "BCI": "Boo Cinema - BCi",
    "DD": "Dandelion Depths - DD",
    "CCF": "Cheep Cheep Falls - CCF",
    "GBR": "Great ? Block Ruins - GBR",
    "RDDJ": "Dino Dino Jungle (GCN) - rDDJ",
    "DDJ": "Dino Dino Jungle (GCN) - rDDJ",
    "PS": "Peach Stadium - PS",
    "FO": "Faraway Oasis - FO",
    "RKTB": "Koopa Troopa Beach (SNES) - rKTB",
    "KTB": "Koopa Troopa Beach (SNES) - rKTB",
    "RWSH": "Wario Shipyard (3DS) - rWSh",
    "WSH": "Wario Shipyard (3DS) - rWSh",
    "RSHS": "Sky-High Sundae (Tour) - rSHS",
    "SHS": "Sky-High Sundae (Tour) - rSHS",
    "SP": "Starview Peak - SP",
    "RDKP": "DK Pass (DS) - rDKP",
    "DKP": "DK Pass (DS) - rDKP",
    "RAF": "Airship Fortress (DS) - rAF",
    "AF": "Airship Fortress (DS) - rAF",
    "RWS": "Wario Stadium (N64) - rWS",
    "RSGB": "Shy Guy Bazaar (3DS) - rSGB",
    "SGB": "Shy Guy Bazaar (3DS) - rSGB",
    "WS": "Whistletop Summit - WS",
    "RDH": "Desert Hills (DS) - rDH",
    "DH": "Desert Hills (DS) - rDH",
    "DKS": "DK Spaceport - DKS",
    "CC": "Crown City - CC",
    "MBC": "Mario Bros. Circuit - MBC",

    "RMC1": "Mario Circuit 1 (SNES) - rMC1",
    "RMC2": "Mario Circuit 2 (SNES) - rMC2",
    "RMC3": "Mario Circuit 3 (SNES) - rMC3",
    "RGV1": "Ghost Valley 1 (SNES) - rGV1",
    "RGV2": "Ghost Valley 2 (SNES) - rGV2",
    "RGV3": "Ghost Valley 3 (SNES) - rGV3",
    "RCI1": "Choco Island 1 (SNES) - rCI1",
    "RCI2": "Choco Island 2 (SNES) - rCI2",
    "RKB1": "Koopa Beach 1 (SNES) - rKB1",
    "RKB": "Koopa Beach 1 (SNES) - rKB1",
    "RVL1": "Vanilla Lake 1 (SNES) - rVL1",
    "MC1": "Mario Circuit 1 (SNES) - rMC1",
    "MC2": "Mario Circuit 2 (SNES) - rMC2",
    "MC3": "Mario Circuit 3 (SNES) - rMC3",
    "GV1": "Ghost Valley 1 (SNES) - rGV1",
    "GV2": "Ghost Valley 2 (SNES) - rGV2",
    "GV3": "Ghost Valley 3 (SNES) - rGV3",
    "CI1": "Choco Island 1 (SNES) - rCI1",
    "CI2": "Choco Island 2 (SNES) - rCI2",
    "KB1": "Koopa Beach 1 (SNES) - rKB1",
    "KB": "Koopa Beach 1 (SNES) - rKB1",
    "VL1": "Vanilla Lake 1 (SNES) - rVL1",
    "VL": "Vanilla Lake 1 (SNES) - rVL1",
    "RVL": "Vanilla Lake 1 (SNES) - rVL1",

    "MBC2": "Mario Bros. Circuit 2 - MBC2",
    "SSS2": "Salty Salty Speedway 2 - SSS2",
    "RDKP2": "DK Pass 2 (DS) - rDKP2",
    "DKP2": "DK Pass 2 (DS) - rDKP2",
    "RKTB2": "Koopa Troopa Beach 2 (SNES) - rKTB2",
    "KTB2": "Koopa Troopa Beach 2 (SNES) - rKTB2",
    "RWS2": "Wario Stadium 2 (N64) - rWS2",
    "RAF2": "Airship Fortress 2 (DS) - rAF2",
    "AF2": "Airship Fortress 2 (DS) - rAF2",
    "RSGB2": "Shy Guy Bazaar 2 (3DS) - rSGB2",
    "SGB2": "Shy Guy Bazaar 2 (3DS) - rSGB2",
    "RDH2": "Desert Hills 2 (DS) - rDH2",
    "DH2": "Desert Hills 2 (DS) - rDH2"
}

emojis = {
    "RPB": "<:rPB:1389656673500528680>",
    "PB": "<:rPB:1389656673500528680>",
    "SSS": "<:SSS:1389656659877695598>",
    "RR": "<:RR:1389656648490025113>",
    "RMC": "<:rMC:1389656639350771814>",
    "MC": "<:rMC:1389656639350771814>",
    "AH": "<:AH:1389656629951205527>",
    "BC": "<:BC:1389656620987977760>",
    "RTF": "<:rTF:1389656605817049178>",
    "TF": "<:rTF:1389656605817049178>",
    "RCM": "<:rCM:1389656590990311507>",
    "CM": "<:rCM:1389656590990311507>",
    "RMMM": "<:rMMM:1389656573122711614>",
    "MMM": "<:rMMM:1389656573122711614>",
    "DBB": "<:DBB:1389656564347961374>",
    "BCI": "<:BCi:1389656556009947256>",
    "DD": "<:DD:1389656537831571516>",
    "CCF": "<:CCF:1389656526876180510>",
    "GBR": "<:GBR:1389656508022788218>",
    "RDDJ": "<:rDDJ:1389656479971147890>",
    "DDJ": "<:rDDJ:1389656479971147890>",
    "PS": "<:PS:1389656462602539038>",
    "FO": "<:FO:1389656450527137933>",
    "RKTB": "<:rKTB:1389656437948678235>",
    "KTB": "<:rKTB:1389656437948678235>",
    "RWSH": "<:rWSh:1389656406956707960>",
    "WSH": "<:rWSh:1389656406956707960>",
    "RSHS": "<:rSHS:1389656391228199104>",
    "SHS": "<:rSHS:1389656391228199104>",
    "SP": "<:SP:1389656377550700625>",
    "RDKP": "<:rDKP:1389656363764023297>",
    "DKP": "<:rDKP:1389656363764023297>",
    "RAF": "<:rAF:1389656348333178940>",
    "AF": "<:rAF:1389656348333178940>",
    "RWS": "<:rWS:1389656338946199776>",
    "RSGB": "<:rSGB:1389656322424963122>",
    "SGB": "<:rSGB:1389656322424963122>",
    "RDH": "<:rDH:1389656310945026169>",
    "DH": "<:rDH:1389656310945026169>",
    "DKS": "<:DKS:1389656299402170492>",
    "WS": "<:WS:1389656280767139930>",
    "CC": "<:CC:1389656259443163300>",
    "MBC": "<:MBC:1389656225691734108>",

    "RMC1": "<:rMC1:1550560800912048198>",
    "RMC2": "<:rMC2:1550560857149145170>",
    "RMC3": "<:rMC3:1550560893128015993>",
    "RGV1": "<:rGV1:1550560922282758194>",
    "RGV2": "<:rGV2:1550560954927022170>",
    "RGV3": "<:rGV3:1550560985163763863>",
    "RCI1": "<:rCI1:1550561027928752188>",
    "RCI2": "<:rCI2:1550561060967157883>",
    "MC1": "<:rMC1:1550560800912048198>",
    "MC2": "<:rMC2:1550560857149145170>",
    "MC3": "<:rMC3:1550560893128015993>",
    "GV1": "<:rGV1:1550560922282758194>",
    "GV2": "<:rGV2:1550560954927022170>",
    "GV3": "<:rGV3:1550560985163763863>",
    "CI1": "<:rCI1:1550561027928752188>",
    "CI2": "<:rCI2:1550561060967157883>",
    "RKB1": "<:rKB1:1550561094840615013>",
    "KB1": "<:rKB1:1550561094840615013>",
    "KB": "<:rKB1:1550561094840615013>",
    "RKB": "<:rKB1:1550561094840615013>",
    "RVL1": "<:rVL1:1550561123764281484>",
    "VL1": "<:rVL1:1550561123764281484>",
    "RVL": "<:rVL1:1550561123764281484>",
    "VL": "<:rVL1:1550561123764281484>",

    "MBC2": "<:rMBC2:1575576567273365524>",
    "SSS2": "<:rSSS2:1575576703277731951>",
    "RDKP2": "<:rDKP2:1575577747672141928>",
    "DKP2": "<:rDKP2:1575577747672141928>",
    "RKTB2": "<:rKTB2:1575576630946955374>",
    "KTB2": "<:rKTB2:1575576630946955374>",
    "RWS2": "<:rWS2:1575576732575080559>",
    "RAF2": "<:rAF2:1575576676316745808>",
    "AF2": "<:rAF2:1575576676316745808>",
    "RSGB2": "<:rSGB2:1575576766657986702>",
    "SGB2": "<:rSGB2:1575576766657986702>",
    "RDH2": "<:rDH2:1575576599351398451>",
    "DH2": "<:rDH2:1575576599351398451>"


}

DB_PATH = "stats.db"
MAX_TRACK_PERFORMANCES = 50


def init_stats_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS performances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guild_id INTEGER NOT NULL,
            track_tag TEXT NOT NULL,
            diff INTEGER NOT NULL,
            placements TEXT NOT NULL,
            timestamp REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_track_history
        ON performances(guild_id, track_tag, timestamp DESC)
    """)

    conn.commit()
    conn.close()


def normalize_track_tag(track_tag):
    aliases = {
        "RPB": "PB",
        "RMC": "MC",
        "RTF": "TF",
        "RCM": "CM",
        "RMMM": "MMM",
        "RDDJ": "DDJ",
        "RKTB": "KTB",
        "RWSH": "WSH",
        "RSHS": "SHS",
        "RDKP": "DKP",
        "RAF": "AF",
        "RSGB": "SGB",
        "RDH": "DH",
        "MC1": "RMC1",
        "MC2": "RMC2",
        "MC3": "RMC3",
        "GV1": "RGV1",
        "GV2": "RGV2",
        "GV3": "RGV3",
        "CI1": "RCI1",
        "CI2": "RCI2",
        "KB1": "RKB1",
        "RKB": "RKB1",
        "KB": "RKB1",
        "RVL": "RVL1",
        "VL1": "RVL1",
        "VL": "RVL1",
        "RSGB2": "SGB2",
        "RDKP2": "DKP2",
        "RKTB2": "KTB2",
        "RAF2": "AF2",
        "RDH2": "DH2"

}

    return aliases.get(track_tag.upper(), track_tag.upper())

OLD_COMMANDS = {
    "warstart": "warstart", "ws": "warstart",
    "addpenalty": "addpenalty", "ap": "addpenalty",
    "removepenalty": "removepenalty", "rp": "removepenalty",
    "setchannel": "setchannel", "sc": "setchannel",
    "obs": "obs",
    "endwar": "endwar", "ew": "endwar",
    "back": "back",
    "serverlist": "serverlist",
    "editrace": "editrace", "er": "editrace",
    "trackstats": "trackstats", "ts": "trackstats",
}


async def warn_old_command(message):
    words = message.content.split()
    if not words or not words[0].startswith("!"):
        return False

    old_name = words[0][1:].lower()
    new_name = OLD_COMMANDS.get(old_name)
    if new_name is None:
        return False

    try:
        await message.reply(
            f"`!{old_name}` is no longer supported. Use `/{new_name}` instead.\n"
            "-# To keep up to date with every Kiwi Bot update, please join: "
            "<https://discord.gg/9cWJ7958sX>",
            mention_author=False)
    except discord.Forbidden:
        pass
    return True

def save_track_performance(guild_id, track_tag, diff, placements):
    track_tag = normalize_track_tag(track_tag)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO performances
        (guild_id, track_tag, diff, placements, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (
        guild_id,
        track_tag,
        diff,
        json.dumps(placements),
        time.time()
    ))

    performance_id = cursor.lastrowid

    cursor.execute("""
        DELETE FROM performances
        WHERE guild_id = ?
          AND track_tag = ?
          AND id NOT IN (
              SELECT id
              FROM performances
              WHERE guild_id = ?
                AND track_tag = ?
              ORDER BY timestamp DESC
              LIMIT ?
          )
    """, (
        guild_id,
        track_tag,
        guild_id,
        track_tag,
        MAX_TRACK_PERFORMANCES
    ))

    conn.commit()
    conn.close()

    return performance_id


def get_track_performances(guild_id, track_tag):
    track_tag = normalize_track_tag(track_tag)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, diff, placements, timestamp
        FROM performances
        WHERE guild_id = ?
          AND track_tag = ?
        ORDER BY timestamp DESC
        LIMIT ?
    """, (
        guild_id,
        track_tag,
        MAX_TRACK_PERFORMANCES
    ))

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row[0],
            "diff": row[1],
            "placements": json.loads(row[2]),
            "timestamp": row[3]
        }
        for row in rows
    ]

def delete_track_performance(performance_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM performances
        WHERE id = ?
    """, (performance_id,))

    conn.commit()
    conn.close()

def update_track_performance(performance_id, track_tag, diff, placements):
    track_tag = normalize_track_tag(track_tag)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE performances
        SET track_tag = ?,
            diff = ?,
            placements = ?,
            timestamp = ?
        WHERE id = ?
    """, (
        track_tag,
        diff,
        json.dumps(placements),
        time.time(),
        performance_id
    ))

    conn.commit()
    conn.close()

init_stats_db()

async def send_error_to_channel(error_text: str):
    await bot.wait_until_ready()
    channel = bot.get_channel(ERROR_CHANNEL_ID)
    if channel:
        if len(error_text) > 1900:
            chunks = [error_text[i:i+1900] for i in range(0, len(error_text), 1900)]
            for chunk in chunks:
                await channel.send(f"```py\n{chunk}\n```")
        else:
            await channel.send(f"```py\n{error_text}\n```")

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error):
    error_text = "".join(traceback.format_exception(type(error), error, error.__traceback__))
    await send_error_to_channel(error_text)
    msg = "Internal error."
    if interaction.response.is_done():
        await interaction.followup.send(msg, ephemeral=True)
    else:
        await interaction.response.send_message(msg, ephemeral=True)

@bot.event
async def on_error(event, *args, **kwargs):
    error_text = traceback.format_exc()
    await send_error_to_channel(f"Ignoring exception in {event}:\n{error_text}")

def push_war_state_to_firebase(guild_id):
    state = get_war_state(guild_id)
    server_key = str(guild_id)

    data = {
        "teams": [state.get('team_tag', 'Team A'), state.get('opponent_tag', 'Team B')],
        "scores": [sum(state.get('team_scores', [])), sum(state.get('opponent_scores', []))],
        "dif": f"+{sum(state.get('team_scores', [])) - sum(state.get('opponent_scores', []))}",
        "win": sum(state.get('team_scores', [])) > sum(state.get('opponent_scores', [])),
        "left": state.get('total_races', 12) - state.get('current_race', 1) + 1
    }

    ref = db.reference(f'/server/{server_key}')
    ref.set(data)
    
def handle_exception(loop, context):
    error = context.get("exception")
    if error:
        error_text = "".join(traceback.format_exception(type(error), error, error.__traceback__))
    else:
        error_text = context.get("message", "Unknown error")
    asyncio.create_task(send_error_to_channel(error_text))

try:
    loop = asyncio.get_running_loop()
except RuntimeError:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

loop.set_exception_handler(handle_exception)

def get_war_state(guild_id):
    if guild_id not in war_states:
        war_states[guild_id] = {
            'current_race': 1,
            'total_races': 12,
            'team_scores': [],
            'opponent_scores': [],
            'results': [],
            'war_active': False,
            'current_track': None,
            'tracks': [],
            'team_tag': None,
            'opponent_tag': None,
            'channel_id': None,
            'penalties': {'team': 0, 'opponent': 0}
        }
    return war_states[guild_id]

def save_war_state():
    with open("state.json", "w") as f:
        json.dump(war_states, f)

    for gid, state in war_states.items():
        if isinstance(gid, int) or (isinstance(gid, str) and gid.isdigit()):
            push_war_state_to_firebase(gid)
        

def load_war_states():
    global war_states
    if os.path.exists("state.json"):
        try:
            with open("state.json", "r") as f:
                war_states = {int(k): v for k, v in json.load(f).items()}
        except Exception:
            war_states = {}

load_war_states()

def calculate_points(positions):
    points_table = [15, 12, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
    return sum(points_table[pos - 1] for pos in positions if 1 <= pos <= 12)

def parse_positions(s: str):
    result = []

    tokens = re.split(r"[\s,]+", s.strip())

    for token in tokens:
        if '-' in token:
            start_str, end_str = token.split('-')
            
            start_list = []
            i = 0
            while i < len(start_str):
                if start_str[i:i+2] == "12":
                    start_list.extend([1, 2])
                    i += 2
                elif start_str[i:i+2] in ["10", "11"]:
                    start_list.append(int(start_str[i:i+2]))
                    i += 2
                else:
                    start_list.append(int(start_str[i]))
                    i += 1
            
            end_list = []
            i = 0
            while i < len(end_str):
                if end_str[i:i+2] in ["10","11","12"]:
                    end_list.append(int(end_str[i:i+2]))
                    i += 2
                else:
                    end_list.append(int(end_str[i]))
                    i += 1

            if not start_list or not end_list:
                continue

            range_start = start_list[-1] + 1
            range_end = end_list[0] - 1
            
            if range_start <= range_end:
                mid_range = list(range(range_start, range_end + 1))
            else:
                mid_range = []

            result.extend(start_list + mid_range + end_list)
            continue

        i = 0
        while i < len(token):
            if token[i:i+2] == "12":
                result.extend([1, 2])
                i += 2
            elif token[i:i+2] in ["10", "11"]:
                result.append(int(token[i:i+2]))
                i += 2
            else:
                result.append(int(token[i]))
                i += 1

    return sorted(set(result))

def load_track_bg(track_tag=None):
    base_path = "tracks_bg"

    if track_tag:
        candidates = [f"BG{track_tag}.png", f"BG{track_tag}.jpg"]
    else:
        candidates = ["BG.png", "BG.jpg"]

    for filename in candidates:
        filepath = os.path.join(base_path, filename)
        if os.path.exists(filepath):
            return Image.open(filepath).convert("RGBA")
        
    default_file = os.path.join(base_path, "BG.png")
    if os.path.exists(default_file):
        return Image.open(default_file).convert("RGBA")

    return Image.new("RGBA", (800, 600), (0, 0, 0, 0))
        
def get_embed_color(diff):
    max_diff = 70  
    diff = max(-max_diff, min(diff, max_diff))

    if diff > 0:
        green = 255
        red = int(255 * (max_diff - diff) / max_diff)
    elif diff < 0:
        red = 255
        green = int(255 * (max_diff + diff) / max_diff)
    else:
        red = 255
        green = 255

    blue = 0

    return discord.Color.from_rgb(red, green, blue)

@bot.tree.command(name="warstart", description="Start a war")
@app_commands.guild_only()
@app_commands.describe(team_tag="Your tag", opponent_tag="Opponent tag")
async def warstart(interaction: discord.Interaction, team_tag: str, opponent_tag: str):
    if not team_tag or not opponent_tag:
        await interaction.response.send_message("Use: /warstart <your_tag> <opponent_tag>", ephemeral=True)
        return

    await interaction.response.defer()
        
    state = get_war_state(interaction.guild.id)
    state.update({
        'current_race': 1,
        'team_scores': [],
        'opponent_scores': [],
        'results': [],
        'war_active': True,
        'current_track': None,
        'team_tag': team_tag,
        'opponent_tag': opponent_tag,
        'channel_id': interaction.channel.id,
        'penalties': {'team': 0, 'opponent': 0},
        'tracks': []
    })
    summary_messages[interaction.guild.id] = None
    db.reference(f'/server/{interaction.guild.id}').delete()
    save_war_state()
    await interaction.followup.send(f"War started: `{team_tag}` vs `{opponent_tag}` in {interaction.channel.mention}!")

@bot.tree.command(name="addpenalty", description="Add a penalty")
@app_commands.guild_only()
async def addpenalty(interaction: discord.Interaction,
                     team: Literal["team", "opponent"],
                     amount: app_commands.Range[int, 1]):
    await interaction.response.defer()
    state = get_war_state(interaction.guild_id)
    state['penalties'][team] += amount
    save_war_state()
    await interaction.followup.send(f"{amount} points penalty added to {team}.")

@bot.tree.command(name="removepenalty", description="Remove a penalty")
@app_commands.guild_only()
async def removepenalty(interaction: discord.Interaction,
                        team: Literal["team", "opponent"],
                        amount: app_commands.Range[int, 1]):
    await interaction.response.defer()
    state = get_war_state(interaction.guild_id)
    state['penalties'][team] = max(0, state['penalties'][team] - amount)
    save_war_state()
    await interaction.followup.send(f"Penalty removed. Current penalty: {state['penalties'][team]} points.")


@bot.tree.command(name="setchannel", description="Set the war channel")
@app_commands.guild_only()
async def setchannel(interaction: discord.Interaction, channel: Optional[discord.TextChannel] = None):
    await interaction.response.defer()
    channel = channel or interaction.channel
    state = get_war_state(interaction.guild_id)
    state['channel_id'] = channel.id
    save_war_state()
    await interaction.followup.send(f"Set channel: {channel.mention}.")

@bot.tree.command(name="obs", description="Overlay URL")
@app_commands.guild_only()
async def obs(interaction: discord.Interaction):
    url = f"{public_url}/index.html?server={interaction.guild_id}"
    await interaction.response.send_message(f"Overlay URL: {url}")

def get_graph_font(size, bold=False):
    fonts = [
        "C:/Windows/Fonts/arialbd.ttf" if bold
        else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]

    for path in fonts:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue

    return ImageFont.load_default()



CONFIG = {
    "team": "ΔΩ",
    "opponent": "βλ",
    "scores": [
        4,
        24,
        64,
        40,
        24,
        -16,
        -56,
        -46,
        -18,
        -2,
        -6,
        2
    ],
    "team_color": "#ff415a",
    "opp_color": "#4294ff",
    "line": "#f5f8ff",
    "panel": "#0a1a14",
    "panel_center_op": 0.53,
    "panel_edge_op": 1,
    "panel_follow_bg": True,
    "opacity": 0.69,
    "fade": 1,
    "line_width": 4,
    "blur": 0,
    "darkness": 0.22,
    "show_values": True,
    "show_grid": True,
    "show_race": True,
    "font_paths": [
        "Splatoon2.otf"
    ],
    "offsets": {
        "chart": [
            0,
            0
        ],
        "title": [
            0,
            0
        ],
        "subtitle": [
            0,
            0
        ],
        "final": [
            50,
            0
        ],
        "finalLabel": [
            50,
            0
        ],
        "races": [
            0,
            0
        ],
        "raceLabel": [
            0,
            0
        ]
    }
}

FALLBACK_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
MUTED = "#8296b4"
TEXT = "#f5f8ff"


@lru_cache(maxsize=None)
def font(size):
    for path in CONFIG["font_paths"] + FALLBACK_FONTS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def fmt(n):
    s = str(int(n)) if float(n).is_integer() else str(n)
    return ("+" + s) if n > 0 else s


def create_war_graph(team_tag, opp_tag, diff, bg_img):
    c = CONFIG
    W, H = 1200, 675
    TEAM, OPP, LINE = c["team_color"], c["opp_color"], c["line"]
    t1 = team_tag or c["team"]
    t2 = opp_tag or c["opponent"]
    scores = diff if diff else c["scores"]
    base = bytes.fromhex(c["panel"].lstrip("#"))
    panel_rgb = (base[0], base[1], base[2])

    def o(name):
        return c["offsets"].get(name, [0, 0])

    if bg_img is not None:
        bg = bg_img.convert("RGB")
        scale = max(W / bg.width, H / bg.height)
        bg = bg.resize((math.ceil(bg.width * scale), math.ceil(bg.height * scale)), Image.Resampling.LANCZOS)
        ox, oy = (bg.width - W) // 2, (bg.height - H) // 2
        bg = bg.crop((ox, oy, ox + W, oy + H))
        if c["panel_follow_bg"]:
            avg = bg.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
            panel_rgb = tuple(int(panel_rgb[k] * 0.7 + avg[k] * 0.3) for k in range(3))
        img = bg.filter(ImageFilter.GaussianBlur(c["blur"])).convert("RGBA")
    else:
        img = Image.new("RGBA", (W, H))
        g = ImageDraw.Draw(img)
        for yy in range(H):
            t = yy / (H - 1)
            g.line((0, yy, W, yy), fill=(int(18 + (7 - 18) * t), int(38 + (17 - 38) * t), int(29 + (12 - 29) * t), 255))
    img.alpha_composite(Image.new("RGBA", (W, H), (3, 14, 10, int(255 * c["darkness"]))))

    def overlay(fn):
        nonlocal img
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fn(ImageDraw.Draw(layer))
        img = Image.alpha_composite(img, layer)

    def text(xy, s, size, fill, anchor="ls"):
        ImageDraw.Draw(img).text(xy, s, font=font(size), fill=fill, anchor=anchor)

    pw, ph = 1170, 645
    c_op, e_op = c["panel_center_op"], c["panel_edge_op"]
    gx, gy = 300, 168
    grad_small = Image.new("L", (gx, gy))
    px_data = [
        int(255 * (c_op + (e_op - c_op) * min(1.0, math.hypot((x - gx / 2) / (gx / 2), (y - gy / 2) / (gy / 2)) / 1.25)))
        for y in range(gy)
        for x in range(gx)
    ]
    grad_small.putdata(px_data)
    grad_alpha = grad_small.resize((pw, ph), Image.Resampling.BILINEAR)

    round_mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(round_mask).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=25, fill=255)
    final_alpha = ImageChops.multiply(grad_alpha, round_mask)

    panel_layer = Image.new("RGBA", (pw, ph), (*panel_rgb, 255))
    panel_layer.putalpha(final_alpha)
    img.alpha_composite(panel_layer, (15, 15))
    overlay(lambda g: g.rounded_rectangle((15, 15, W - 15, H - 15), radius=25, outline=(100, 130, 170, 128), width=2))

    dx, dy = o("title")
    tw = ImageDraw.Draw(img).textlength(t1, font=font(52))
    text((60 + dx, 83 + dy), t1, 52, TEAM)
    text((75 + tw + dx, 79 + dy), "vs", 27, TEXT)
    text((120 + tw + dx, 83 + dy), t2, 52, OPP)
    dx, dy = o("subtitle")
    text((62 + dx, 125 + dy), "WAR PERFORMANCE", 17, MUTED)
    final = scores[-1]
    dx, dy = o("final")
    text((1090 + dx, 88 + dy), fmt(final), 65, TEAM if final > 0 else OPP if final < 0 else TEXT, "rs")
    dx, dy = o("finalLabel")
    text((1090 + dx, 125 + dy), "FINAL GAP", 16, MUTED, "rs")

    cdx, cdy = o("chart")
    L, R, T, B = 110 + cdx, 1125 + cdx, 185 + cdy, 525 + cdy
    m = max([abs(n) for n in scores] + [20])
    limit = max(20, math.ceil(m / 20) * 20 + 10)

    def point(i, n):
        return (int(L + i * (R - L) / max(1, len(scores) - 1)), int(B - (n + limit) / (2 * limit) * (B - T)))

    pts = [point(i, n) for i, n in enumerate(scores)]
    zero = point(0, 0)[1]
    levels = [-limit, -limit // 2, 0, limit // 2, limit]

    if c["show_grid"]:
        def grid(g):
            for n in levels:
                yy = point(0, n)[1]
                if n == 0:
                    g.line((L, yy, R, yy), fill=(245, 248, 255, 230), width=2)
                else:
                    x = L
                    while x < R:
                        g.line((x, yy, min(x + 7, R), yy), fill=(110, 135, 165, 89), width=1)
                        x += 14
            for xx, _ in pts:
                y = T
                while y < B:
                    g.line((xx, y, xx, min(y + 7, B)), fill=(110, 135, 165, 77), width=1)
                    y += 15
        overlay(grid)
        for n in levels:
            text((L - 20, point(0, n)[1] + 5), "0" if n == 0 else fmt(n), 16, MUTED, "rs")

    shapes = {"pos": Image.new("L", (W, H), 0), "neg": Image.new("L", (W, H), 0)}
    draws = {k: ImageDraw.Draw(s) for k, s in shapes.items()}

    def add(poly, positive):
        draws["pos" if positive else "neg"].polygon(poly, fill=255)

    for i in range(len(scores) - 1):
        a, b = pts[i], pts[i + 1]
        va, vb = scores[i], scores[i + 1]
        if va * vb < 0:
            cx = int(a[0] + (0 - va) / (vb - va) * (b[0] - a[0]))
            add([a, (cx, zero), (a[0], zero)], va > 0)
            add([(cx, zero), b, (b[0], zero)], vb > 0)
        else:
            add([a, b, (b[0], zero), (a[0], zero)], va >= 0 and vb >= 0)

    def gradient_mask(shape, y_far):
        span = (y_far - zero) or -1
        col = Image.new("L", (1, H))
        for yy in range(H):
            t = min(1, max(0, (yy - zero) / span))
            col.putpixel((0, yy), int(255 * c["opacity"] * (1 - c["fade"] * (1 - t))))
        return ImageChops.multiply(shape, col.resize((W, H)))

    for key, color, y_far in [("pos", TEAM, min([zero] + [p[1] for p in pts])), ("neg", OPP, max([zero] + [p[1] for p in pts]))]:
        layer = Image.new("RGBA", (W, H), color)
        layer.putalpha(gradient_mask(shapes[key], y_far))
        img = Image.alpha_composite(img, layer)

    ImageDraw.Draw(img).line(pts, fill=LINE, width=c["line_width"], joint="curve")
    for i, (xx, yy) in enumerate(pts):
        ImageDraw.Draw(img).ellipse((xx - 7, yy - 7, xx + 7, yy + 7), fill=LINE)
        if c["show_values"]:
            col = TEAM if scores[i] > 0 else OPP if scores[i] < 0 else "#ffffff"
            text((xx, yy - 19 if scores[i] >= 0 else yy + 28), fmt(scores[i]), 17, col, "ms")

    if c["show_race"]:
        rdx, rdy = o("races")
        cps = [(int(110 + i * (1125 - 110) / max(1, len(scores) - 1)) + rdx, 575 + rdy) for i in range(len(scores))]
        overlay(lambda g: [g.ellipse((px - 21, py - 21, px + 21, py + 21), outline=(120, 145, 175, 204), width=2) for px, py in cps])
        for i, (px, py) in enumerate(cps):
            text((px, py), str(i + 1), 17, TEXT, "mm")
    dx, dy = o("raceLabel")
    text((75 + dx, 625 + dy), "RACE PROGRESSION", 16, MUTED)
    return img.convert("RGB")


async def finish_war(guild_id, destination):
    state = get_war_state(guild_id)
    if not state['results']:
        await destination.send("No races played yet.")
        return

    bg_img = load_track_bg(state['results'][-1]['track_tag'])
    team_tag = state.get('team_tag', "Team A")
    opp_tag = state.get('opponent_tag', "Team B")

    state['war_active'] = False
    save_war_state()
    embed = format_summary_embed(guild_id)

    team_scores = state['team_scores']
    opp_scores = state['opponent_scores']
    team_cum = [sum(team_scores[:i + 1]) for i in range(len(team_scores))]
    opp_cum = [sum(opp_scores[:i + 1]) for i in range(len(opp_scores))]
    diff = [t - o for t, o in zip(team_cum, opp_cum)]

    loop = asyncio.get_running_loop()
    graph_img = await loop.run_in_executor(
        None,
        create_war_graph,
        team_tag,
        opp_tag,
        diff,
        bg_img
    )

    final_buf = io.BytesIO()
    graph_img.save(final_buf, format="PNG")
    final_buf.seek(0)

    if summary_messages.get(guild_id):
        try:
            await summary_messages[guild_id].delete()
        except (discord.NotFound, discord.HTTPException):
            pass
    summary_messages[guild_id] = None

    embed.set_image(url="attachment://war_summary.png")
    await destination.send(embed=embed, file=discord.File(final_buf, filename="war_summary.png"))


@bot.tree.command(name="endwar", description="End the current war")
@app_commands.guild_only()
async def endwar(interaction: discord.Interaction):
    await interaction.response.defer()
    await finish_war(interaction.guild_id, interaction.followup)


@bot.tree.command(name="back", description="Cancel the last race")
@app_commands.guild_only()
async def back(interaction: discord.Interaction):
    await interaction.response.defer()
    state = get_war_state(interaction.guild_id)
    if state['current_race'] <= 1:
        await interaction.followup.send("Can't go back if at first race.")
        return
    state['current_race'] -= 1

    if state['results']:
        stats_id = state['results'][-1].get('stats_id')
        if stats_id:
            delete_track_performance(stats_id)

    for key in ['team_scores', 'opponent_scores', 'results']:
        if state[key]:
            state[key].pop()
    if state.get('tracks'):
        state['tracks'].pop()
    state['current_track'] = None
    save_war_state()
    await interaction.followup.send(f"Race {state['current_race']} cancelled.")


@bot.tree.command(name="serverlist", description="Server list (owner only)")
async def serverlist(interaction: discord.Interaction):
    if not await bot.is_owner(interaction.user):
        await interaction.response.send_message("Not allowed.", ephemeral=True)
        return
    names = [f"{g.name} ({g.id})" for g in bot.guilds]
    await interaction.response.send_message("\n".join(names), ephemeral=True)
    
@bot.tree.command(name="editrace", description="Edit a race (track, placements or both)")
@app_commands.guild_only()
@app_commands.describe(race_number="Race number", track="Track tag", placements="Placements, e.g. 1 2 5 8 9 12")
async def editrace(interaction: discord.Interaction, race_number: app_commands.Range[int, 1],
                   track: Optional[str] = None, placements: Optional[str] = None):
    guild_id = interaction.guild_id
    state = get_war_state(guild_id)

    if not track and not placements:
        await interaction.response.send_message("Specify at least the track or the placements.", ephemeral=True)
        return
    if race_number > len(state['results']):
        await interaction.response.send_message("Invalid race number.", ephemeral=True)
        return

    current_result = state['results'][race_number - 1]

    track_tag = track.strip().upper() if track else current_result.get('track_tag')
    if track_tag not in track_names:
        await interaction.response.send_message("Unknown track tag.", ephemeral=True)
        return

    if placements:
        try:
            new_placements = parse_positions(placements)
        except ValueError:
            await interaction.response.send_message("Invalid placements.", ephemeral=True)
            return
        new_placements = sorted(set(p for p in new_placements if 1 <= p <= 12))
        if 1 <= len(new_placements) < 6:
            missing = [p for p in range(12, 0, -1) if p not in new_placements]
            new_placements = sorted(new_placements + missing[:6 - len(new_placements)])
        if len(new_placements) != 6:
            await interaction.response.send_message(
                "Placements need to be 6 different numbers between 1 and 12.", ephemeral=True)
            return
    else:
        new_placements = current_result['placements']

    await interaction.response.defer()

    opponent_set = set(range(1, 13)) - set(new_placements)
    team_points = calculate_points(new_placements)
    opponent_points = calculate_points(opponent_set)

    stats_id = current_result.get('stats_id')
    if stats_id:
        update_track_performance(stats_id, track_tag, team_points - opponent_points, new_placements)
    else:
        stats_id = save_track_performance(guild_id, track_tag, team_points - opponent_points, new_placements)

    state['results'][race_number - 1] = {
        'race': race_number,
        'track_tag': track_tag,
        'track_name': track_names[track_tag],
        'team_points': team_points,
        'opponent_points': opponent_points,
        'placements': new_placements,
        'stats_id': stats_id
    }
    state['team_scores'][race_number - 1] = team_points
    state['opponent_scores'][race_number - 1] = opponent_points

    while len(state['tracks']) < race_number:
        state['tracks'].append(None)
    state['tracks'][race_number - 1] = track_tag

    save_war_state()

    if not state['war_active']:
        await finish_war(guild_id, interaction.followup)
        return

    if summary_messages.get(guild_id):
        try:
            await summary_messages[guild_id].delete()
        except (discord.NotFound, discord.HTTPException):
            pass

    embed = format_summary_embed(guild_id)
    summary_messages[guild_id] = await interaction.channel.send(embed=embed)
    await interaction.followup.send(f"Race number {race_number} updated.")

@bot.tree.command(name="trackstats", description="Stats for a track, or the ranking of all tracks")
@app_commands.guild_only()
async def trackstats(interaction: discord.Interaction, track_tag: Optional[str] = None):
    if not track_tag:
        await show_track_ranking(interaction)
        return

    track_tag = track_tag.upper()

    if track_tag not in track_names:
        await interaction.response.send_message("Unknown track tag.")
        return

    normalized = normalize_track_tag(track_tag)
    performances = get_track_performances(interaction.guild.id, normalized)

    if not performances:
        await interaction.response.send_message(f"No stats available for **{track_names[track_tag]}**.")
        return

    diffs = [p["diff"] for p in performances]

    wins = sum(1 for d in diffs if d > 0)
    losses = sum(1 for d in diffs if d < 0)
    draws = sum(1 for d in diffs if d == 0)

    total = len(performances)
    winrate = wins / total * 100
    avg_diff = sum(diffs) / total

    best = max(performances, key=lambda p: p["diff"])
    worst = min(performances, key=lambda p: p["diff"])

    def format_placements(placements):
        return "`" + ", ".join(map(str, placements)) + "`"

    last_5 = performances[:5]

    last_5_str = "`" + "  ".join(
        f"{p['diff']:+}"
        for p in reversed(last_5)
    ) + "`"

    emoji = emojis.get(track_tag, '')

    embed = discord.Embed(
        title=f"{emoji} {track_names[track_tag]} | Last {total}",
        color=EMBED_COLOR
    )

    summary = (
        f"**W/L/T:** {wins} / {losses} / {draws}\n"
        f"**Win rate:** {winrate:.1f}%\n\n"
        f"**Avg diff:** {avg_diff:+.2f}\n"
        f"**Best:** {best['diff']:+} | {format_placements(best['placements'])}\n"
        f"**Worst:** {worst['diff']:+} | {format_placements(worst['placements'])}\n\n"
        f"**Last 5:**\n{last_5_str}"
    )

    embed.description = summary

    await interaction.response.send_message(embed=embed)


async def show_track_ranking(interaction: discord.Interaction):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT track_tag, diff
        FROM performances
        WHERE guild_id = ?
        ORDER BY timestamp DESC
    """, (interaction.guild.id,))

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        await interaction.response.send_message("No track statistics available yet.")
        return

    track_data = {}

    for track_tag, diff in rows:
        track_data.setdefault(track_tag, [])

        if len(track_data[track_tag]) < MAX_TRACK_PERFORMANCES:
            track_data[track_tag].append(diff)

    rankings = []

    for track_tag, diffs in track_data.items():
        if not diffs:
            continue

        avg_diff = sum(diffs) / len(diffs)
        rankings.append((track_tag, avg_diff, len(diffs)))

    rankings.sort(key=lambda x: x[1], reverse=True)

    lines = [
        f"**{i}. {emojis.get(tag, '')} {track_names.get(tag, tag)}** Avg: {avg:+.2f} ({count} race{'s' if count != 1 else ''})"
        for i, (tag, avg, count) in enumerate(rankings, start=1)
    ]

    embed = discord.Embed(
        title="Track Rankings",
        description="\n".join(lines),
        color=EMBED_COLOR
    )

    await interaction.response.send_message(embed=embed)

def format_summary_embed(guild_id):
    state = get_war_state(guild_id)

    raw_team_total = sum(state['team_scores'])
    raw_opp_total = sum(state['opponent_scores'])

    team_penalty = state['penalties'].get('team', 0)
    opp_penalty = state['penalties'].get('opponent', 0)

    total_team = raw_team_total - team_penalty
    total_opp = raw_opp_total - opp_penalty
    diff_total = total_team - total_opp

    color = get_embed_color(diff_total)

    team_tag = state.get('team_tag', 'nostro')
    opp_tag = state.get('opponent_tag', 'avversario')

    embed = discord.Embed(
        title=f"{team_tag} vs {opp_tag}",
        description=f"{total_team} - {total_opp} ({diff_total:+})",
        color=color
    )

    wins = losses = draws = 0

    for result in state['results']:
        race = result['race']
        emoji = emojis.get(result['track_tag'], '❓')
        name = f"{race} - {emoji} {result['track_name']}"
        
        placements_str = "`" + ", ".join(map(str, result['placements'])) + "`"
        diff_race = result['team_points'] - result['opponent_points']
        value = f"{result['team_points']} : {result['opponent_points']} ({diff_race:+}) | {placements_str}"
        embed.add_field(name=name, value=value, inline=False)

        if diff_race > 0:
            wins += 1
        elif diff_race < 0:
            losses += 1
        else:
            draws += 1

    if team_penalty > 0 or opp_penalty > 0:
        pen_msg = ""
        if team_penalty > 0:
            pen_msg += f"**{team_tag}**: -{team_penalty} punti\n"
        if opp_penalty > 0:
            pen_msg += f"**{opp_tag}**: -{opp_penalty} punti"
        embed.add_field(name="Penalties", value=pen_msg, inline=False)

    summary = f"W: **{wins}**  L: **{losses}**"
    if draws > 0:
        summary += f"  T: **{draws}**"
    embed.add_field(name="Stats", value=summary, inline=False)

    embed.set_footer(text="Kiwi by marionee - 1.6.0",)
    return embed


@bot.tree.command(name="activewars", description="Show all active wars (restricted)")
async def activewars(interaction: discord.Interaction):

    if interaction.user.id != 834128119048044634:
        await interaction.response.send_message(
            "Not allowed.",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    active_wars = []

    for guild in bot.guilds:
        state = war_states.get(guild.id)

        if not state or not state.get("war_active", False):
            continue

        team_tag = state.get("team_tag") or "?"
        opponent_tag = state.get("opponent_tag") or "?"

        current_race = state.get("current_race", 1)
        total_races = state.get("total_races", 12)

        current_track = state.get("current_track")

        if current_track:
            track = track_names.get(current_track, current_track)
            race_info = f"Race {current_race}/{total_races}\n{track}"
        else:
            race_info = (
                f"Race {current_race}/{total_races}\n"
                "Waiting for track selection"
            )

        team_score = (
            sum(state.get("team_scores", []))
            - state.get("penalties", {}).get("team", 0)
        )

        opponent_score = (
            sum(state.get("opponent_scores", []))
            - state.get("penalties", {}).get("opponent", 0)
        )

        active_wars.append({
            "guild": guild.name,
            "team": team_tag,
            "opponent": opponent_tag,
            "race": race_info,
            "score": f"{team_score} - {opponent_score}"
        })

    if not active_wars:
        await interaction.followup.send(
            "No active wars found.",
            ephemeral=True
        )
        return

    embeds = []

    for i in range(0, len(active_wars), 10):

        embed = discord.Embed(
            title="Active Wars",
            color=EMBED_COLOR
        )

        for war in active_wars[i:i + 10]:
            embed.add_field(
                name=f"- {war['guild']}",
                value=(
                    f"**Matchup:** `{war['team']}` vs `{war['opponent']}`\n"
                    f"**Race:** {war['race']}\n"
                    f"**Score:** `{war['score']}`"
                ),
                inline=False
            )

        embed.set_footer(
            text=f"Active wars: {len(active_wars)}"
        )

        embeds.append(embed)

    await interaction.followup.send(
        embeds=embeds,
        ephemeral=True
    )


@bot.event
async def on_message(message):
    
    if message.author.id == 1388648962193494287 or not message.guild:
        return

    if not message.author.bot and await warn_old_command(message):
        return
    
    guild_id = message.guild.id
    state = get_war_state(guild_id)
        
    if state.get('channel_id') and message.channel.id != state['channel_id']:
        return

    content = message.content.strip()
    tag = content.upper()
    if tag in track_names and state['war_active']:
        state['current_track'] = tag

        embed = discord.Embed(
            title=f"{track_names[tag]}",
            color=EMBED_COLOR
        )

        embed.set_author(name="Next track:")

        embed.set_image(
            url=f"https://raw.githubusercontent.com/marionwq/kiwiMKWDWARBOT/main/tracks_thumbnail/{tag.lower()}thumbnail.jpg?raw=true"
         )

        embed.set_footer(text="Map: © Super Mario Wiki")

        await message.channel.send(embed=embed)

        return

    if state['war_active']:
        try:
            placements = parse_positions(content)
        except ValueError:
            return
        if 1 <= len(placements) < 6:
            all_pos = list(range(12, 0, -1))
            missing = [p for p in all_pos if p not in placements]
            placements += missing[:6 - len(placements)]
        placements = sorted(set(placements))

        if len(placements) == 6:            
            track_tag = state['current_track'] or 'N/A'
            track_name = track_names.get(track_tag, 'Unknown')
            team_set = set(placements)
            opponent_set = set(range(1, 13)) - team_set
            team_pts = calculate_points(placements)
            opp_pts = calculate_points(opponent_set)
            race = state['current_race']

            stats_id = save_track_performance(
                guild_id,
                track_tag,
                team_pts - opp_pts,
                placements
            )

            state['team_scores'].append(team_pts)
            state['opponent_scores'].append(opp_pts)
            state['results'].append({
                'race': race,
                'track_tag': track_tag,
                'track_name': track_name,
                'team_points': team_pts,
                'opponent_points': opp_pts,
                'placements': placements,
                'stats_id': stats_id
            })

            
            
            state['tracks'].append(track_tag)

            

            if summary_messages.get(guild_id):
                try:
                    await summary_messages[guild_id].delete()
                except:
                    pass
            
            if race < state['total_races']:
                state['current_race'] += 1
                state['current_track'] = None
                save_war_state()
            else:
                save_war_state()
                await finish_war(guild_id, message.channel)
                return

            embed = format_summary_embed(guild_id)
            summary_messages[guild_id] = await message.channel.send(embed=embed)
            return

from collections import defaultdict
from datetime import datetime
try:
    from zoneinfo import ZoneInfo, available_timezones
except ImportError:
    from backports.zoneinfo import ZoneInfo, available_timezones
from discord.ext import tasks

MAX_TIMES = 10
DEFAULT_TIMEZONE = "Europe/Rome"
OWNER_ID = 834128119048044634  # the only user allowed to use /warplanning-set
AUTO_PATH = "planning_auto.json"
TIMEZONES_PATH = "planning_timezones.json"
PLANNING_STATUSES = {
    "✅": "Can",
    "❕": "Can sub",
    "❔": "Not sure",
    "❌": "Can't",
}
planning_locks = defaultdict(asyncio.Lock)

PLANNING_SECTIONS = {status: f"{status} {name}" for status, name in PLANNING_STATUSES.items()}
PLANNING_SECTIONS["dropped"] = "❌ Dropped"


def read_planning_embed(embed):
    """Read hour and lists straight from the message. None if it's not a planning."""
    match = re.fullmatch(r"War (\d{1,2})(?: \(\+\d\))?", embed.title or "")
    if not match:
        return None

    lists = {}
    for field in embed.fields:
        header = field.name.rsplit(" (", 1)[0]
        for status, name in PLANNING_SECTIONS.items():
            if name == header:
                lists[status] = [int(i) for i in re.findall(r"<@!?(\d+)>", field.value)]

    return int(match.group(1)), lists


def update_answer(lists, user_id, choice):
    current = next((s for s, users in lists.items() if user_id in users), None)

    if choice == "❌" and current in ("✅", "❕", "dropped"):
        choice = "dropped"

    if choice == current:
        return

    if current:
        lists[current].remove(user_id)
    lists.setdefault(choice, []).append(user_id)


def build_planning_embed(hour, lists=None, thread_id=None):
    lists = lists or {}

    available = len(lists.get("✅", [])) + len(lists.get("❕", []))
    title = f"War {hour}"
    if 3 <= available < 6:
        title += f" (+{6 - available})"

    description = f"Thread: <#{thread_id}>" if thread_id else None
    embed = discord.Embed(title=title, description=description, color=EMBED_COLOR)

    for status, header in PLANNING_SECTIONS.items():
        users = lists.get(status, [])
        if not users:
            continue  
        value = ", ".join(f"<@{user_id}>" for user_id in users)
        embed.add_field(name=f"{header} ({len(users)})", value=value[:1024], inline=False)

    return embed


def read_thread_id(embed):
    match = re.search(r"<#(\d+)>", embed.description or "")
    return int(match.group(1)) if match else None


async def update_thread(msg, hour, lists, thread_id, user_id, choice):
    """Create the thread at 6 can/sub, then add newcomers. Return the thread id."""
    available = lists.get("✅", []) + lists.get("❕", [])
    thread = None

    try:
        if thread_id:
            try:
                thread = bot.get_channel(thread_id) or await bot.fetch_channel(thread_id)
            except discord.NotFound:
                thread_id = None  

        if thread:
            if choice not in ("✅", "❕") or user_id not in available:
                return thread_id
            if thread.archived:
                await thread.edit(archived=False)
            to_add = [user_id]
        elif len(available) >= 6:
            thread = await msg.channel.create_thread(
                name=f"War {hour}",
                type=discord.ChannelType.private_thread,
                auto_archive_duration=1440)
            # lets /makelineup find the planning again
            await thread.send(f"Planning: {msg.jump_url}")
            to_add = available
        else:
            return thread_id

        for uid in to_add:
            try:
                await thread.add_user(discord.Object(id=uid))
            except discord.HTTPException:
                await send_error_to_channel(traceback.format_exc())
        return thread.id

    except (discord.HTTPException, AttributeError):
        await send_error_to_channel(traceback.format_exc())
        return thread.id if thread else thread_id


async def apply_answer(msg, data, user_id, choice):
    """Update lists, thread and embed. Call it while holding the message lock."""
    hour, lists = data
    update_answer(lists, user_id, choice)
    thread_id = await update_thread(
        msg, hour, lists, read_thread_id(msg.embeds[0]), user_id, choice)
    await msg.edit(embed=build_planning_embed(hour, lists, thread_id))


def parse_hours(text):
    """'20 21 22' -> [20, 21, 22]. None if invalid."""
    tokens = [t for t in re.split(r"[\s,]+", text.strip()) if t]
    if not tokens or not all(t.isdecimal() and 0 <= int(t) <= 23 for t in tokens):
        return None
    hours = list(dict.fromkeys(int(t) for t in tokens)) 
    return hours if len(hours) <= MAX_TIMES else None


def parse_roles(text, interaction):
    """'@A @B' -> ([ids], None), or (None, error message)."""
    if not text:
        return [], None
    if re.sub(r"<@&\d+>|[\s,]", "", text):
        return None, "Invalid roles. Mention them, e.g. `@Team1 @Team2`."

    ids = list(dict.fromkeys(int(i) for i in re.findall(r"<@&(\d+)>", text)))
    can_ping_all = interaction.channel.permissions_for(interaction.user).mention_everyone
    for role_id in ids:
        role = interaction.guild.get_role(role_id)
        if role is None or role.is_default():
            return None, "Unknown role."
        if not role.mentionable and not can_ping_all:
            return None, f"You're not allowed to ping {role.name}."
    return ids, None


async def post_planning(channel, hours, role_ids=()):
    for hour in hours:
        msg = await channel.send(embed=build_planning_embed(hour))
        for emoji in PLANNING_STATUSES:
            await msg.add_reaction(emoji)

    if role_ids: 
        await channel.send(
            " ".join(f"<@&{role_id}>" for role_id in role_ids),
            allowed_mentions=discord.AllowedMentions(
                everyone=False, users=False,
                roles=[discord.Object(id=role_id) for role_id in role_ids]))

@bot.tree.command(name="warplanning-create", description="6v6 availability")
@app_commands.guild_only()
@app_commands.describe(times="War hours separated by spaces, e.g. 20 21 22",
                       roles="Roles to ping, e.g. @Member @Trial")
async def warplanning_create(interaction: discord.Interaction, times: str,
                             roles: Optional[str] = None):
    hours = parse_hours(times)
    if hours is None:
        await interaction.response.send_message(
            "Invalid times. Example: `20 21 22`", ephemeral=True)
        return

    role_ids, error = parse_roles(roles, interaction)
    if error:
        await interaction.response.send_message(error, ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    try:
        await post_planning(interaction.channel, hours, role_ids)
    except discord.Forbidden:
        await interaction.followup.send(
            "Missing permissions in this channel.", ephemeral=True)
        return
    await interaction.followup.send("Planning created.", ephemeral=True)


def load_auto():
    if not os.path.exists(AUTO_PATH):
        return {}
    with open(AUTO_PATH) as f:
        return json.load(f)


def save_auto(config):
    with open(AUTO_PATH, "w") as f:
        json.dump(config, f)


def load_timezones():
    if not os.path.exists(TIMEZONES_PATH):
        return {}
    with open(TIMEZONES_PATH) as f:
        return json.load(f)


def channel_timezone(channel_id):
    return ZoneInfo(load_timezones().get(str(channel_id), DEFAULT_TIMEZONE))


@bot.tree.command(name="autoplanning-timezone", description="Set the automatic planning timezone for this channel")
@app_commands.guild_only()
@app_commands.describe(timezone="e.g. Europe/London, America/New_York, Asia/Tokyo")
async def autoplanning_timezone(interaction: discord.Interaction, timezone: str):
    if timezone not in available_timezones():
        await interaction.response.send_message(
            "Unknown timezone. Pick one from the suggestions.", ephemeral=True)
        return

    timezones = load_timezones()
    timezones[str(interaction.channel_id)] = timezone
    with open(TIMEZONES_PATH, "w") as f:
        json.dump(timezones, f)

    now = datetime.now(ZoneInfo(timezone))
    config = load_auto()
    entry = config.get(str(interaction.channel_id))
    if entry and now.hour >= entry["post_at"]:
        entry["last_run"] = str(now.date())
        save_auto(config)

    await interaction.response.send_message(
        f"Timezone for this channel set to `{timezone}` (now {now:%H:%M}).")


@autoplanning_timezone.autocomplete("timezone")
async def timezone_autocomplete(interaction: discord.Interaction, current: str):
    query = current.lower().replace(" ", "_")
    matches = sorted(tz for tz in available_timezones() if query in tz.lower())
    return [app_commands.Choice(name=tz, value=tz) for tz in matches[:25]]


@bot.tree.command(name="autoplanning-setup", description="Setup an automatic planning in this channel")
@app_commands.guild_only()
@app_commands.describe(time="Hour to post them, e.g. 06 (Use /autoplanning-timezone to set timezone, default is Italian)", times="War hours, e.g. 20 21 22", roles="Roles to ping, e.g. @Member @Trial")
async def autoplanning_setup(interaction: discord.Interaction, time: str, times: str,
                             roles: Optional[str] = None):
    post_at = parse_hours(time)
    hours = parse_hours(times)
    if post_at is None or len(post_at) != 1 or hours is None:
        await interaction.response.send_message(
            "Invalid format. Example: time `06`, times `20 21 22`", ephemeral=True)
        return

    role_ids, error = parse_roles(roles, interaction)
    if error:
        await interaction.response.send_message(error, ephemeral=True)
        return

    timezone = channel_timezone(interaction.channel_id)
    now = datetime.now(timezone)
    config = load_auto()
    config[str(interaction.channel_id)] = {
        "post_at": post_at[0],
        "hours": hours,
        "roles": role_ids,
        "last_run": str(now.date()) if now.hour >= post_at[0] else None,
    }
    save_auto(config)

    listing = ", ".join(f"{h:02d}" for h in hours)
    await interaction.response.send_message(
        f"Every day at {post_at[0]:02d}:00 ({timezone.key}) planning will be posted for {listing} here.")


@bot.tree.command(name="autoplanning-stop", description="Disable automatic planning in this channel")
@app_commands.guild_only()
async def autoplanning_stop(interaction: discord.Interaction):
    config = load_auto()
    if config.pop(str(interaction.channel_id), None) is None:
        await interaction.response.send_message("Automatic planning is not enabled here.", ephemeral=True)
        return
    save_auto(config)
    await interaction.response.send_message("Automatic planning has been disabled.")


@tasks.loop(seconds=30)
async def auto_planning_loop():
    for channel_id, entry in list(load_auto().items()):
        now = datetime.now(channel_timezone(channel_id))
        today = str(now.date())
        if now.hour != entry["post_at"] or entry["last_run"] == today:
            continue

        config = load_auto()
        if channel_id not in config:
            continue
        config[channel_id]["last_run"] = today
        save_auto(config)

        try:
            channel = (bot.get_channel(int(channel_id))
                       or await bot.fetch_channel(int(channel_id)))
            await post_planning(channel, entry["hours"], entry.get("roles", []))
        except Exception:
            await send_error_to_channel(traceback.format_exc())


@bot.listen("on_ready")
async def start_auto_planning():
    if not auto_planning_loop.is_running():
        auto_planning_loop.start()


@bot.listen()
async def on_raw_reaction_add(payload):
    emoji = str(payload.emoji)
    if payload.user_id == bot.user.id or emoji not in PLANNING_STATUSES:
        return
    if payload.member is None or payload.member.bot:
        return

    async with planning_locks[payload.message_id]:
        channel = (bot.get_channel(payload.channel_id)
                   or await bot.fetch_channel(payload.channel_id))
        msg = await channel.fetch_message(payload.message_id)

        if msg.author.id != bot.user.id or not msg.embeds:
            return
        data = read_planning_embed(msg.embeds[0])
        if data is None:
            return

        await apply_answer(msg, data, payload.user_id, emoji)

        try:
            await msg.remove_reaction(payload.emoji, payload.member)
        except discord.Forbidden:
            pass  


async def find_planning(thread):
    """The planning message the thread comes from, or None."""
    async for m in thread.history(limit=10, oldest_first=True):
        match = re.search(r"/channels/\d+/(\d+)/(\d+)", m.content)
        if m.author.id == bot.user.id and m.content.startswith("Planning:") and match:
            channel_id, message_id = map(int, match.groups())
            channel = bot.get_channel(channel_id) or await bot.fetch_channel(channel_id)
            return await channel.fetch_message(message_id)
    return None


def lineup_text(hour, lists, team, host, minutes):
    can = lists.get("✅", [])
    subs = can[6:] + lists.get("❕", []) 

    lines = [f"Lu {hour} {team}", ""]
    lines += [f"<@{u}>" for u in can[:6]]
    if subs:
        lines += ["", "Sub:"] + [f"<@{u}>" for u in subs]
    lines += ["", f"Host {host} Op :{minutes:02d}"]
    return "\n".join(lines)


@bot.tree.command(name="makelineup", description="Create the lineup (use it in the war thread)")
@app_commands.guild_only()
@app_commands.rename(open_minute="open")
@app_commands.describe(channel="Where to post the lineup", team="Opponent team",
                       host="Who hosts", open_minute="Minute the room opens, e.g. 00")
async def makelineup(interaction: discord.Interaction, channel: discord.TextChannel,
                     team: str, host: str, open_minute: app_commands.Range[int, 0, 59]):
    if not isinstance(interaction.channel, discord.Thread):
        await interaction.response.send_message(
            "Error: use this command in the war thread.", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    try:
        msg = await find_planning(interaction.channel)
        data = read_planning_embed(msg.embeds[0]) if msg and msg.embeds else None
        if data is None:
            await interaction.followup.send(
                "Error: this thread doesn't come from a planning.", ephemeral=True)
            return

        hour, lists = data
        text = lineup_text(hour, lists, team, host, open_minute)
        await channel.send(text, allowed_mentions=discord.AllowedMentions(
            users=True, roles=False, everyone=False))
    except discord.NotFound:
        await interaction.followup.send("Error: the planning no longer exists.", ephemeral=True)
        return
    except discord.Forbidden:
        await interaction.followup.send("Missing permissions.", ephemeral=True)
        return

    await interaction.followup.send(f"Lineup posted in {channel.mention}.", ephemeral=True)


@bot.tree.command(name="warplanning-set", description="Add someone to a planning (restricted)")
@app_commands.guild_only()
@app_commands.describe(member="Who to add", hour="War hour of the planning", status="Availability")
async def warplanning_set(interaction: discord.Interaction, member: discord.Member,
                          hour: app_commands.Range[int, 0, 23],
                          status: Literal["can", "can sub", "not sure", "can't"]):
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("Not allowed.", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    emoji = {"can": "✅", "can sub": "❕", "not sure": "❔", "can't": "❌"}[status]

    try:
        async for found in interaction.channel.history(limit=200):
            if found.author.id != bot.user.id or not found.embeds:
                continue
            data = read_planning_embed(found.embeds[0])
            if data is None or data[0] != hour:
                continue

            async with planning_locks[found.id]:
                msg = await interaction.channel.fetch_message(found.id)
                await apply_answer(msg, read_planning_embed(msg.embeds[0]), member.id, emoji)

            await interaction.followup.send(
                f"{member.mention} set as {status} for War {hour}.", ephemeral=True)
            return
    except discord.Forbidden:
        await interaction.followup.send("Missing permissions.", ephemeral=True)
        return

    await interaction.followup.send(
        f"No planning for War {hour} found in this channel.", ephemeral=True)

def run_flask():
    app.run(host="0.0.0.0", port=13047)  

threading.Thread(target=run_flask, daemon=True).start()

if __name__ == "__main__":
    load_dotenv()
    bot.run(os.getenv("TOKEN"))
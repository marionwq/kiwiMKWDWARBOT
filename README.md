[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
# 🥝 Kiwi – Mario Kart World War Bot

Kiwi is a **Discord bot** designed to manage **Mario Kart World wars**.  
It track live scores for clan wars, track stats, OBS overlay, 6v6 planning and lineups.

---

## Features

- Start and manage wars with customizable team tags  
- Record races by simply typing track tags and placements  
- Automatic score calculation (team vs opponent)  
- Edit past races (`/editrace`) or go back to the previous one (`/back`)  
- Apply or remove penalties (`/addpenalty`, `/removepenalty`)  
- End a war and generate a **final summary embed** with stats and graphs. Background is dependant on last race's track
- Dynamic embed color that changes from green (positive difference) to red (negative difference)  
- Multi-server support (each server keeps its own war state)  
- Statistics saved in a server-based database 
- Real time updating OBS overlay
- War gathering plannings, with automatic private thread creation.

## Commands

- `/warstart <your_tag> <opponent_tag>`  | Start a new war |
- `/setchannel [channel link/tag/id]` | Set the current channel as war log channel |
- `/addpenalty <team/opponent> <points>` | Add penalty points |
- `/removepenalty <team/opponent> <points>` | Remove penalty points |
- `/back` | Cancel the last recorded race |
- `/editrace <race_number> [track_tag] [placements]` | Edit an existing race. `[track_tag]` and `[placements]` are optional. |
- `/endwar` | Finish the war and generate the final summary |
- `/obs` | Returns the overlay OBS browser url. |
- `/trackstats [track_tag]` | Returns statistics relative to the selected track. If no track is selected general statistics are showed. |
- `/warplanning-create <times> [roles]` | Creates a war gathering, with responsive reactions and automatic private thread creation with the members that canned up. |
- `/makelinup <channel> <team> <host> <open>` | Sends a line-up message in the specified channel to notify the members of the planned clan war. |
- `/autoplanning-setup <time> <times> [roles]` | Sets up a daily planning in the channel the command is used in. Pings roles if requested. |
- `/autoplanning-timezone <timezone>` | Sets the timezone for the automatic planning. |
- `/autoplanning-stop` | Stops the automatic planning. |

### War:  
- You can type a **track tag** (e.g. `DBB`) to set the next race track.  
- You can input **placements** (e.g. `1367912` , `1-467`, `1489`) directly, and Kiwi will record the race.  

## Installation

1. Click [here](https://discord.com/oauth2/authorize?client_id=1388648962193494287&permissions=125952&scope=bot) to invite the bot to your own server. The permissions needed are listed in the page right before inviting the bot.

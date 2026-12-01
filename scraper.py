# Import packages (you may need to install nba_api)
import pandas as pd
import os
import nba_api as nba
from nba_api.stats.endpoints import LeagueDashPlayerStats
# Pull 2026 regular season player box score stats


current_file_dir = os.path.dirname(os.path.abspath(__file__))

players = LeagueDashPlayerStats(
  league_id_nullable="10",
  season="2026",
  season_type_all_star="Regular Season",
  measure_type_detailed_defense="Base",
  per_mode_detailed="PerGame",
  timeout=30,
)
# Store result as a dataframe
players_2026 = players.get_data_frames()[0]
# Clean up column names
players_2026.columns = players_2026.columns.str.lower()
print(players_2026.columns)
# Select relevant columns
players_2026 = players_2026[
[
    "player_id", 
    "player_name", 
    "age", 
    "gp", 
    "min", 
    "oreb", 
    "dreb", 
    "reb",
    "ast", 
    "tov", 
    "stl", 
    "blk", 
    "pf", 
    "pfd", 
    "pts", 
    "plus_minus"
]]

players_2026.to_csv(os.path.join(current_file_dir, "data", "wnba_players.csv"), index=False)
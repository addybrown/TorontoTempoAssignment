import pandas as pd
from model import GameMetaData, BasketballMarkings

class SecondSpectrumProcessing:

    def __init__(self, metadata_dict, basketball_markings_dict):
        # Safely instantiate Pydantic models from the passed dicts
        self.metadata = GameMetaData(**metadata_dict.get("data", {}))
        self.basketball_markings = BasketballMarkings(
           chances = basketball_markings_dict.get("chances", []),
           shots = basketball_markings_dict.get("shots", []),
           picks = basketball_markings_dict.get("picks", [])
        )

    def build_player_reference(self):
       """
       Make the assumption the tempo_player_id is the same as second_spectrum player id
       """

       id_mapping_df = self.build_id_mapping()
       player_mapping = id_mapping_df.query("entity_type == 'player'")
       player_mapping = player_mapping.rename(columns={"id": "source_player_id"})
       player_mapping["source_system"] = "second_spectrum"
       player_mapping["data_type"] = "varchar"
       player_mapping["tempo_player_id"] = player_mapping["source_player_id"]

       cols_to_keep = ["tempo_player_id", "source_player_id", "source_system", "data_type"]

       return player_mapping[cols_to_keep]

    def build_id_mapping(self):
        """
        Builds id_mapping table, 
        """
        dtypes = {
                "id":"string",
                "name":"string",
                "entity_type":"string"
            }

        # For players in id_mapping
        home_players = self.metadata.homeTeam.players
        away_players = self.metadata.awayTeam.players
        all_players = home_players + away_players
        all_players_list = []
        for player in all_players:
            player_record = {
                "id": player.id,
                "name": player.name,
                "entity_type": "player"
            }
            all_players_list.append(player_record)

        players_df = pd.DataFrame(all_players_list)

        # For teams in id_mapping
        home_team = self.metadata.homeTeam
        away_team = self.metadata.awayTeam
        team_list = [home_team, away_team]
        all_teams_list = []
        for team in team_list:
            team_record = {
                "id": team.id,
                "name": team.name,
                "entity_type": "team"
            }
            all_teams_list.append(team_record)

        teams_df = pd.DataFrame(all_teams_list)
        id_mapping = pd.concat([players_df, teams_df]).reset_index(drop=True)
        id_mapping = id_mapping.astype(dtypes)

        return id_mapping

    def build_shots(self):
        dtypes = {
            "id": "string",
            "gameId": "string",
            "season": "int64",
            "period": "int64",
            "possessionId": "string",
            "chanceId": "string",
            "shooterId": "string",
            "shooterName": "string",
            "three":"boolean",
            "fouled": "boolean",
            "assisted": "boolean",
            "distance": "float64",
            "shotType": "string",
            "region": "string",
            "outcome": "string",
            "catchAndShoot": "boolean",
            "contested": "boolean"
        }

        game_id = self.metadata.id
        id_map = self.build_id_mapping()
        player_names = id_map[id_map["entity_type"] == "player"].set_index("id")["name"].to_dict()

        all_shots = []
        for shot in self.basketball_markings.shots:
            shot_record = {
                "id": shot.id,
                "possessionId": shot.possessionId,
                "chanceId": shot.chanceId,
                "gameId": game_id,
                "season": shot.season,
                "period": shot.period,
                "region": shot.region,
                "shotClock": shot.shotClock,
                "shooterId": shot.shooterId,
                "shooterName": player_names.get(shot.shooterId),
                "three": shot.three,
                "outcome":shot.outcome,
                "fouled": shot.fouled,
                "assisted": shot.assisted,
                "distance": shot.distance,
                "shotType": shot.shotType,
                "catchAndShoot": shot.catchAndShoot,
                "contested": shot.contested
            }
            all_shots.append(shot_record)

        shots_df = pd.DataFrame(all_shots)
        if not shots_df.empty:
            shots_df = shots_df.astype(dtypes)
        return shots_df

    def build_chance(self):
        dtypes = {
            "id":"string",
            "possessionId":"string",
            "gameId":"string",
            "season":"int64",
            "period":"int64",
            "offTeamId":"string",
            "offTeamName":"string",
            "ptsScored":"int64"
        }

        game_id = self.metadata.id
        all_chances = []
        team_mapping = {
            self.metadata.homeTeam.id: self.metadata.homeTeam.name,
            self.metadata.awayTeam.id: self.metadata.awayTeam.name
        }
        for chance in self.basketball_markings.chances:
            chance_record = {
                "id": chance.id,
                "possessionId": chance.possessionId,
                "gameId": game_id,
                "season": chance.season,
                "period": chance.period,
                "offTeamId": chance.offTeamId,
                "offTeamName": team_mapping.get(chance.offTeamId),
                "ptsScored": chance.ptsScored,
                "defTeamId": chance.defTeamId,
                "defTeamName": team_mapping.get(chance.defTeamId)
            }
            all_chances.append(chance_record)

        chances_df = pd.DataFrame(all_chances)
        if not chances_df.empty:
            chances_df = chances_df.astype(dtypes)
        return chances_df

    def build_picks(self):
        dtypes = {
            "id": "string",
            "gameId": "string",
            "season": "int64",
            "chanceId": "string",
            "possessionId": "string",
            "direct": "boolean",
            "offTeamId": "string",
            "offTeamName": "string",
            "defTeamId": "string",
            "defTeamName": "string",
            "ballhandlerId": "string",
            "ballhandlerName": "string",
            "screenerId": "string",
            "screenerName": "string",
            "ballhandlerDefId": "string",
            "ballhandlerDefName": "string",
            "screenerDefId": "string",
            "screenerDefName": "string",
            "bhrDefType": "string",
            "scrDefType": "string",
            "rollPop": "string",
            "bhrOutcomes":"object",
            "":"object"
        }

        game_id = self.metadata.id
        season = self.metadata.year
        id_map = self.build_id_mapping()
        name_mapping = id_map.set_index("id")["name"].to_dict()

        all_picks = []
        for pick in self.basketball_markings.picks:
            pick_record = {
                "id": pick.id,
                "gameId": game_id,
                "season": season,
                "chanceId": pick.chanceId,
                "possessionId": pick.possessionId,
                "direct": pick.direct,
                "offTeamId": pick.offTeamId,
                "offTeamName": name_mapping.get(pick.offTeamId),
                "defTeamId": pick.defTeamId,
                "defTeamName": name_mapping.get(pick.defTeamId),
                "ballhandlerId": pick.ballhandlerId,
                "ballhandlerName": name_mapping.get(pick.ballhandlerId),
                "screenerId": pick.screenerId,
                "screenerName": name_mapping.get(pick.screenerId),
                "ballhandlerDefId": pick.ballhandlerDefId,
                "ballhandlerDefName": name_mapping.get(pick.ballhandlerDefId),
                "screenerDefId": pick.screenerDefId,
                "screenerDefName": name_mapping.get(pick.screenerDefId),
                "bhrDefType": pick.bhrDefType,
                "scrDefType": pick.scrDefType,
                "rollPop": pick.rollPop,
                "bhrOutcomes": pick.bhrOutcomes
            }
            all_picks.append(pick_record)

        picks_df = pd.DataFrame(all_picks)
        existing_dtypes = {k: v for k, v in dtypes.items() if k in picks_df.columns}
        if not picks_df.empty:
            picks_df = picks_df.astype(existing_dtypes)

        return picks_df
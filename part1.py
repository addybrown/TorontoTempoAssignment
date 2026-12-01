import os
import json
import pandas as pd
import logging
from build import SecondSpectrumProcessing

if __name__ == "__main__":
    current_file_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(current_file_dir, "data")
    output_path = os.path.join(current_file_dir, "output_files")

    id_mappings_list = []
    chance_list = []
    shot_list = []
    picks_list = []
    player_reference_list = []

    data_dir_path = os.listdir(data_dir)
    for file_path in data_dir_path:
        if os.path.isdir(os.path.join(data_dir, file_path)):
            metadata_path = os.path.join(data_dir, file_path, "metadata.json")
            basketball_markings_path = os.path.join(data_dir, file_path, "basketball-markings.json")

            #Loads the json files containing both metadata and basketball markings
            with open(metadata_path) as f:
                metadata_dict = json.load(f)
            with open(basketball_markings_path) as f:
                basketball_markings_dict = json.load(f)

            processing_instance = SecondSpectrumProcessing(
                metadata_dict=metadata_dict,
                basketball_markings_dict=basketball_markings_dict
            )

            id_mapping_df = processing_instance.build_id_mapping()
            chance_df = processing_instance.build_chance()
            shot_df = processing_instance.build_shots()
            picks_df = processing_instance.build_picks()

            #Quick Validation to ensure files are complete
            picks_chance_df = picks_df.merge(chance_df, left_on = "chanceId", right_on = "id", suffixes=("_pick", "_chance"), how="inner")
            if picks_chance_df["period"].max() < 4:
                print(picks_chance_df["period"].max())
                logging.warning(f"Game in {file_path} may be incomplete or missing data")

            if chance_df["period"].max() < 4:
                logging.warning(f"Game in {file_path} may be incomplete or missing data")

            if shot_df["period"].max() < 4:
                logging.warning(f"Game in {file_path} may be incomplete or missing data")

            player_reference = processing_instance.build_player_reference()

            id_mappings_list.append(id_mapping_df)
            chance_list.append(chance_df)
            shot_list.append(shot_df)
            picks_list.append(picks_df)
            player_reference_list.append(player_reference)

    id_mappings_df = pd.concat(id_mappings_list, ignore_index=True)
    # Repeated roster entries across games are expected, but conflicting IDs are not.
    id_mappings_df = id_mappings_df.drop_duplicates()
    if id_mappings_df["id"].duplicated().any():
        raise ValueError("Conflicting names or entity types found for an ID")

    chance_df = pd.concat(chance_list, ignore_index=True)
    shots_df = pd.concat(shot_list, ignore_index=True)
    picks_df = pd.concat(picks_list, ignore_index=True)
    player_reference_df = pd.concat(player_reference_list, ignore_index=True).drop_duplicates(subset = ["tempo_player_id","source_player_id"])

    id_mappings_df.to_csv(os.path.join(output_path, "id_mappings.csv"), index=False)
    chance_df.to_csv(os.path.join(output_path, "chance.csv"), index=False)
    shots_df.to_csv(os.path.join(output_path, "shots.csv"), index=False)
    picks_df.to_csv(os.path.join(output_path, "picks.csv"), index=False)
    player_reference_df.to_csv(os.path.join(output_path, "player_reference.csv"), index=False)



# TempoAssignment

## Setup Instructions 

#### Install Requirements
```{bash}
pip install -r requirements.txt
```

#### Run Assignment Modules 
```{bash}
python part1.py
jupyter nbconvert --to notebook --execute --inplace part2.ipynb
jupyter nbconvert --to notebook --execute --inplace part3.ipynb
```

#### Run or test Unit Tests
```{bash}
python validation.py
```

#### Run Scraper to generate WNBA Stats API data
```{bash}
python scraper.py
```

## Repository overview

The main parts are:

- Raw game JSON metadata and markings under [data](data/).
- Pydantic input models in [model.py](model.py).
- Table-building transformations in [build.py](build.py).
- Pipeline and processing in [part1.py](part1.py).
- Validation and Unit Test Running in [validation.py](validation.py) and [unit_tests](unit_tests/).
- Cross-source player mapping and box-score enrichment in [part2.ipynb](part2.ipynb).
- Basketball analysis questions in [part3.ipynb](part3.ipynb).
- Generated CSVs in [output_files](output_files/).

The schema descriptions below reflect the generated CSVs currently in `output_files`. CSV files do not store schema metadata themselves; the listed SQL-style types are the intended relational equivalents of the observed pandas columns.

## Database diagram

```mermaid
erDiagram
    ID_MAPPINGS {
        TEXT id PK "source entity ID"
        TEXT name "entity name"
        TEXT entity_type "player or team"
    }

    CHANCE {
        TEXT id PK
        TEXT possessionId
        TEXT gameId
        INTEGER season
        INTEGER period
        TEXT offTeamId FK "ID_MAPPINGS.id where entity_type=team"
        TEXT offTeamName
        INTEGER ptsScored
        TEXT defTeamId FK "ID_MAPPINGS.id where entity_type=team"
        TEXT defTeamName
    }

    SHOTS {
        TEXT id PK
        TEXT possessionId
        TEXT chanceId FK
        TEXT gameId
        INTEGER season
        INTEGER period
        TEXT region
        REAL shotClock
        TEXT shooterId FK "ID_MAPPINGS.id where entity_type=player"
        TEXT shooterName
        BOOLEAN three
        BOOLEAN outcome
        BOOLEAN fouled
        BOOLEAN assisted
        REAL distance
        TEXT shotType
        BOOLEAN catchAndShoot
        BOOLEAN contested
    }

    PICKS {
        TEXT id PK
        TEXT gameId
        INTEGER season
        TEXT chanceId FK
        TEXT possessionId
        BOOLEAN direct
        TEXT offTeamId FK "ID_MAPPINGS.id where entity_type=team"
        TEXT offTeamName
        TEXT defTeamId FK "ID_MAPPINGS.id where entity_type=team"
        TEXT defTeamName
        TEXT ballhandlerId FK "ID_MAPPINGS.id where entity_type=player"
        TEXT ballhandlerName
        TEXT screenerId FK "ID_MAPPINGS.id where entity_type=player"
        TEXT screenerName
        TEXT ballhandlerDefId FK "ID_MAPPINGS.id where entity_type=player"
        TEXT ballhandlerDefName
        TEXT screenerDefId FK "ID_MAPPINGS.id where entity_type=player"
        TEXT screenerDefName
        TEXT bhrDefType
        TEXT scrDefType
        TEXT rollPop
        JSONB bhrOutcomes "list-like value serialized as JSON"
    }

    PLAYER_REFERENCE {
        TEXT tempo_player_id PK
        TEXT source_player_id PK
        TEXT source_system PK
        TEXT data_type
    }

    WNBA_PLAYERS {
        INTEGER player_id PK
        TEXT player_name
        REAL age
        INTEGER gp
        REAL min
        REAL oreb
        REAL dreb
        REAL reb
        REAL ast
        REAL tov
        REAL stl
        REAL blk
        REAL pf
        REAL pfd
        REAL pts
        REAL plus_minus
    }

    CHANCE ||--o{ SHOTS : "chanceId = id"
    CHANCE ||--o{ PICKS : "chanceId = id"
    ID_MAPPINGS ||--o{ SHOTS : "shooterId; entity_type=player"
    ID_MAPPINGS ||--o{ PICKS : "player IDs; entity_type=player"
    ID_MAPPINGS ||--o{ CHANCE : "offTeamId/defTeamId; entity_type=team"
    ID_MAPPINGS ||--o{ PICKS : "offTeamId/defTeamId; entity_type=team"
    WNBA_PLAYERS ||--o{ PLAYER_REFERENCE : "player_id = source_player_id; source_system=statsapi"
    ID_MAPPINGS ||--o{ PLAYER_REFERENCE : "id = source_player_id; source_system=second_spectrum"
```

The player-reference relationships are conditional joins on `source_system`, not database-enforced foreign keys. Join the numeric WNBA `player_id` to the text `source_player_id` by casting the player ID to text. Event foreign keys enforce ID existence; the player/team entity-type conditions must be validated separately.

### Indexes

- `PICKS (ballhandlerId, screenerId)` — composite index
- `PICKS (gameId)`
- `SHOTS (gameId), (shooterId)`
- `CHANCE (gameId)`
- `PLAYER_REFERENCE (source_system)`

## Data pipeline

### Input models and validation

[model.py](model.py) Defines the pydantic model input "contract"
which creates model definitions for the input metadata and basketball markings json files, and ensures the appropriate cols/keys with their corresponding datatypes exists. 

For example:
- `GameMetaData` requires the game identity/date/description and both team rosters. 
- `Chance` requires identifiers, period/season, teams, outcome, and points. 
- `Shot` requires its chance and shooter identifiers, shot classification fields, and numeric distance. 
- `Pick` requires its chance, possession, team, and participant identifiers; its defense details and outcome list have defaults or are optional.

### Transformation logic

[build.py](build.py) defines `SecondSpectrumProcessing`. During construction it validates the metadata's `data` object as `GameMetaData` and validates the relevant markings arrays as `BasketballMarkings`. Its builder methods create:

1. `id_mappings` — player and team IDs with names and entity types.
2. `chance` — chance event identifiers, team labels, season/period, and points.
3. `shots` — shot events with shooter names resolved from player mappings.
4. `picks` — pick-and-roll participants and defensive details with available names resolved.
5. `player_reference` — a player identity map with the assumption that the Second Spectrum player ID is also the Tempo ID.

The first four are the event/reference datasets; `player_reference` is the additional identity table. All five are exported by the current orchestration.

[part1.py](part1.py) walks each game subdirectory in `data/`, reads `metadata.json` and `basketball-markings.json`, instantiates the processor, calls its builders, concatenates results across games, and writes CSVs to `output_files/`.

# Data and Validation
- Layer 1 -> pydantic Model which acts as a data contract between the raw data and the intial table 
- Layer 2 -> 
- Layer 3 -> Unit Testing with examples

## Unit-test fixtures and validation

[unit_tests/sample_files](unit_tests/sample_files/) contains five paired input fixtures. Two are valid examples (one includes a chance, shot, and pick; one includes a chance and shot). Three isolate model-validation failures:

- Missing metadata `year`.
- Missing chance `ptsScored`.
- A shot `distance` with an invalid list value instead of a numeric value.

[validation.py](validation.py) loads each pair, constructs `SecondSpectrumProcessing`, and checks that valid fixtures proceed through the dataframe builders while invalid fixtures fail at the expected Pydantic field path. The model construction occurs before any builder method is called, so those invalid records are rejected before dataframe processing. Run the fixture checks from the repository root with `python validation.py` (or specify another fixture root with `--fixtures-dir`).

These are fixture-driven validation checks rather than tests implemented with a test framework such as `pytest` or `unittest`.

## Analysis notebooks

### part2.ipynb

[part2.ipynb](part2.ipynb) reads WNBA player box-score data, the generated player reference, and ID mappings. It extends the source-ID mapping using player names for this assignment, joins the shot records to box-score player data using that identity map, and writes an enriched shots CSV. Its markdown explains why source IDs are preferable to joining directly on names and records the simplifying assumption that names align between the data sources. In production, the notebook recommends a more robust ID-matching process with manual verification.

### part3.ipynb

[part3.ipynb](part3.ipynb) answers three questions using the generated tables and enriched data:

1. Which WNBA team had the highest points per chance in 2026?
2. Which Toronto Tempo player made the most three-pointers in 2026? Shots are associated with chances through `shots.chanceId = chance.id`.
3. Which Toronto Tempo ballhandler/screener duo had the most pick-and-roll events?

The notebook contains grouped summaries and outputs for these questions. Its current markdown identifies the Las Vegas Aces for points per chance, Kia Nurse for Toronto made threes, and Kiki Rice with Isabelle Harrison for the most frequent pick-and-roll combination.


## Further Improvements

### Table Improvements

`Shots`
 - add defensive compactness while shot took place, can use a convex hull approach or how tightly a defense packs the paint. 
-  "Measurement of how open a shot is", able to determine/evaluate the ability for a player to score with difficult looks. 
- adding xFG or expected Field Goal percentage

`Chance`
- Add xFG as well as xPtsScored

`Picks`
- Added additional column for screen angle relative to basket. 
- Distance from screener to ball handler
- Body Orientation combine with screen angle relative to basket
- Ball Handler driving angle. 
- Space Differential before and after screen. 

## End to End Infrastructure Improvements 
- Better logging for errors
    - have better logging for errors, especially for basic logic checks to see if data is incomplete 
    - can create logging severity, warning (flag, but don't action), severe (stop pipeline and action right away)
    - build dashboard/distribution using context or knowledge as a report on each pipeline run, comparing expected data, against 
        new data coming in.  
- Use lightweight lakehouse approach
    - instead of paying large compute costs for something like Google Bigquery or Databricks 
    - would put raw .json files into blob-storage(azure) or s3 buckets on aws
    - using `duckdb` can query raw files and have a log file to preserve data lineage
    - when pipeline fails, can always track down original file used to generate the data. 
- Build appropriate postgres-sql data warehouse
- Build CICD 
    - have unit tests automatically run and pass in order for code to push or pr to clear
    - this can be done by creating a yaml file


## Generative AI Usage
- Generation of automated test/unit tests 
- Table creation from code developed in [build.py]
- Don't like the idea of fully autonomous agents, however like the idea of maybe a weekly job which
    - analyzing existing data formats in storage of .json files 
    - provides a report on what has changed, and what it suggests
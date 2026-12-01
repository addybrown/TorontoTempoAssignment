CREATE TABLE second_spectrum.chances (
    id TEXT PRIMARY KEY,
    possessionId TEXT,
    gameId TEXT,
    season INTEGER,
    period INTEGER,
    offTeamId TEXT,
    offTeamName TEXT CHECK (char_length("offTeamName") < 50),
    defTeamId TEXT,
    defTeamName TEXT CHECK (char_length("defTeamName") < 50),
    outcome STRING,
    ptsScored INT CHECK (ptsScored <= 4)
);
CREATE TABLE second_spectrum.chance (
    id TEXT PRIMARY KEY,
    "possessionId" TEXT,
    "gameId" TEXT,
    season INTEGER,
    period INTEGER,
    "offTeamId" TEXT REFERENCES second_spectrum.id_mappings (id),
    "offTeamName" TEXT,
    "ptsScored" INTEGER,
    "defTeamId" TEXT REFERENCES second_spectrum.id_mappings (id),
    "defTeamName" TEXT
);

CREATE INDEX chance_game_id_idx ON second_spectrum.chance ("gameId");
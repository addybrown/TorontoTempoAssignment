CREATE TABLE second_spectrum.picks (
    "id" TEXT PRIMARY KEY,
    "gameId" TEXT,
    "season" INTEGER,
    "chanceId" TEXT REFERENCES second_spectrum.chance (id),
    "possessionId" TEXT,
    "direct" BOOLEAN,
    "offTeamId" TEXT REFERENCES second_spectrum.id_mappings (id),
    "offTeamName" TEXT,
    "defTeamId" TEXT REFERENCES second_spectrum.id_mappings (id),
    "defTeamName" TEXT,
    "ballhandlerId" TEXT REFERENCES second_spectrum.id_mappings (id),
    "ballhandlerName" TEXT,
    "screenerId" TEXT REFERENCES second_spectrum.id_mappings (id),
    "screenerName" TEXT,
    "ballhandlerDefId" TEXT REFERENCES second_spectrum.id_mappings (id),
    "ballhandlerDefName" TEXT,
    "screenerDefId" TEXT REFERENCES second_spectrum.id_mappings (id),
    "screenerDefName" TEXT,
    "bhrDefType" TEXT,
    "scrDefType" TEXT,
    "rollPop" TEXT,
    "bhrOutcomes" JSONB
);

CREATE INDEX picks_ballhandler_screener_idx ON second_spectrum.picks ("ballhandlerId", "screenerId");
CREATE INDEX picks_game_id_idx ON second_spectrum.picks ("gameId");
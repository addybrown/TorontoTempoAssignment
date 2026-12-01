CREATE TABLE second_spectrum.shots (
	id TEXT PRIMARY KEY,
	"possessionId" TEXT,
	"chanceId" TEXT REFERENCES second_spectrum.chance (id),
	"gameId" TEXT,
	season INTEGER,
	period INTEGER,
	region TEXT,
	"shotClock" REAL,
	"shooterId" TEXT REFERENCES second_spectrum.id_mappings (id),
	"shooterName" TEXT,
	three BOOLEAN,
	outcome BOOLEAN,
	fouled BOOLEAN,
	assisted BOOLEAN,
	distance REAL,
	"shotType" TEXT,
	"catchAndShoot" BOOLEAN,
	contested BOOLEAN
);

CREATE INDEX shots_game_id_idx ON second_spectrum.shots ("gameId");
CREATE INDEX shots_shooter_id_idx ON second_spectrum.shots ("shooterId");

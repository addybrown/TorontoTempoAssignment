CREATE SCHEMA IF NOT EXISTS wnba_prod;

-- Source-specific relationships are conditional joins, not unconditional foreign keys.
CREATE TABLE wnba_prod.player_reference (
    tempo_player_id TEXT,
    source_player_id TEXT,
    source_system TEXT,
    data_type TEXT,
    PRIMARY KEY (tempo_player_id, source_player_id, source_system)
);

CREATE INDEX player_reference_source_system_idx ON wnba_prod.player_reference (source_system);
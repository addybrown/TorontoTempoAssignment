CREATE SCHEMA IF NOT EXISTS second_spectrum;

CREATE TABLE second_spectrum.id_mappings (
    id TEXT PRIMARY KEY,
    name TEXT,
    entity_type TEXT
);
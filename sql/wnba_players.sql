CREATE SCHEMA IF NOT EXISTS wnba_prod;

CREATE TABLE wnba_prod.wnba_players (
    player_id INTEGER PRIMARY KEY,
    player_name TEXT,
    age REAL,
    gp INTEGER,
    min REAL,
    oreb REAL,
    dreb REAL,
    reb REAL,
    ast REAL,
    tov REAL,
    stl REAL,
    blk REAL,
    pf REAL,
    pfd REAL,
    pts REAL,
    plus_minus REAL
);
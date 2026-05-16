-- Equibase 2025 Thoroughbred Racing Schema

-- Races Table
CREATE TABLE IF NOT EXISTS races (
    id SERIAL PRIMARY KEY,
    track_code VARCHAR(3) NOT NULL,
    date DATE NOT NULL,
    race_number INTEGER NOT NULL,
    card_type VARCHAR(1) NOT NULL, -- D=Day, E=Evening
    breed_type VARCHAR(2),
    race_type VARCHAR(50),
    purse NUMERIC(12, 2),
    distance NUMERIC(10, 2),
    distance_unit VARCHAR(1), -- F=Furlongs, M=Miles, Y=Yards
    about_distance VARCHAR(1), -- 'A' if about
    surface VARCHAR(1), -- D=Dirt, T=Turf, S=Inner Dirt, etc.
    track_condition VARCHAR(2), -- FT=Fast, FM=Firm, GD=Good, etc.
    weather VARCHAR(20),
    winning_time VARCHAR(10), -- Formatted as M:SS.hh
    fraction_1 VARCHAR(10),
    fraction_2 VARCHAR(10),
    fraction_3 VARCHAR(10),
    fraction_4 VARCHAR(10),
    fraction_5 VARCHAR(10),
    race_text_1 VARCHAR(255),
    race_text_2 VARCHAR(255),
    race_text_3 VARCHAR(255),
    race_text_4 VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT _race_unique_key UNIQUE (track_code, date, race_number, card_type)
);

-- Entries Table (Horse performances)
CREATE TABLE IF NOT EXISTS entries (
    id SERIAL PRIMARY KEY,
    race_id INTEGER REFERENCES races(id) ON DELETE CASCADE,
    horse_name VARCHAR(100) NOT NULL,
    horse_age INTEGER,
    horse_sex VARCHAR(1),
    horse_weight INTEGER,
    jockey_name VARCHAR(100),
    trainer_name VARCHAR(100),
    owner_name VARCHAR(255),
    post_position INTEGER,
    program_number VARCHAR(5),
    odds NUMERIC(10, 2),
    official_finish INTEGER,
    original_finish INTEGER,
    lengths_behind_leader NUMERIC(6, 2),
    speed_rating INTEGER,
    race_comments VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_races_lookup ON races (track_code, date, race_number);
CREATE INDEX idx_entries_race_id ON entries (race_id);
CREATE INDEX idx_entries_horse_name ON entries (horse_name);

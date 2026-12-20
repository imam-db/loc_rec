-- Skema database v2. Idempoten; dimuat oleh `python -m pipeline run --city <slug> --stage load`.
-- Semua isi tabel adalah turunan pipeline dan diganti utuh per kota (ADR 0008).

CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS cities (
    slug          text PRIMARY KEY,
    name          text NOT NULL,
    boundary      geometry(MultiPolygon, 4326) NOT NULL,
    h3_res        smallint NOT NULL,
    display_res   smallint NOT NULL,
    snapshot_date date NOT NULL,
    -- Kategori (label, bobot, area tangkapan, kelengkapan), parameter skor, sumber dan lisensi.
    config        jsonb NOT NULL,
    stats         jsonb NOT NULL,
    loaded_at     timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS admin_areas (
    id                bigserial PRIMARY KEY,
    city_slug         text NOT NULL REFERENCES cities(slug) ON DELETE CASCADE,
    level             text NOT NULL CHECK (level IN ('kecamatan', 'desa')),
    name              text NOT NULL,
    population        integer,
    population_source text,
    geom              geometry(MultiPolygon, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS admin_areas_city_idx ON admin_areas (city_slug, level);
CREATE INDEX IF NOT EXISTS admin_areas_geom_idx ON admin_areas USING gist (geom);

CREATE TABLE IF NOT EXISTS pois (
    id              bigserial PRIMARY KEY,
    city_slug       text NOT NULL REFERENCES cities(slug) ON DELETE CASCADE,
    source          text NOT NULL CHECK (source IN ('overture', 'osm')),
    source_id       text NOT NULL,
    name            text,
    kind            text NOT NULL CHECK (kind IN ('kategori', 'pembangkit', 'lainnya')),
    category        text,
    raw_category    text,
    confidence      real,
    source_datasets text,
    h3              text NOT NULL,
    geom            geometry(Point, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS pois_city_cat_idx ON pois (city_slug, kind, category);
CREATE INDEX IF NOT EXISTS pois_geom_idx ON pois USING gist (geom);

CREATE TABLE IF NOT EXISTS hex_features (
    city_slug     text NOT NULL REFERENCES cities(slug) ON DELETE CASCADE,
    h3            text NOT NULL,
    res           smallint NOT NULL,
    in_city       boolean NOT NULL,
    population    real NOT NULL,
    poi_total     integer NOT NULL,
    road_length_m real NOT NULL,
    road_score    real NOT NULL,
    major_road_m  real,
    desa          text,
    kecamatan     text,
    -- Jumlah POI per kategori usaha (poi_<kategori>), per kelompok pembangkit (gen_<kelompok>),
    -- dan jumlah POI Overture (overture_total, overture_low_conf). Kuncinya bergantung pada konfigurasi kota.
    counts        jsonb NOT NULL,
    geom          geometry(Polygon, 4326) NOT NULL,
    PRIMARY KEY (city_slug, h3)
);
CREATE INDEX IF NOT EXISTS hex_features_geom_idx ON hex_features USING gist (geom);

CREATE TABLE IF NOT EXISTS hex_scores (
    city_slug    text NOT NULL REFERENCES cities(slug) ON DELETE CASCADE,
    category     text NOT NULL,
    h3           text NOT NULL,
    score        smallint NOT NULL CHECK (score BETWEEN 0 AND 100),
    label        text NOT NULL,
    data_quality text NOT NULL CHECK (data_quality IN ('rendah', 'sedang', 'tinggi')),
    factors      jsonb NOT NULL,
    PRIMARY KEY (city_slug, category, h3),
    FOREIGN KEY (city_slug, h3) REFERENCES hex_features (city_slug, h3) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS hex_scores_rank_idx ON hex_scores (city_slug, category, score DESC);

import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine, insert
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from concurrent.futures import ProcessPoolExecutor
from models import Base, Race, Entry

# Database configuration
DEFAULT_PG_URL = "postgresql://postgres:postgres@localhost:5432/equibase"
DB_URL = os.getenv("DATABASE_URL", DEFAULT_PG_URL)

def parse_date(date_str):
    try:
        return datetime.strptime(str(int(float(date_str))), '%Y%m%d').date()
    except Exception:
        return None

def process_file(filepath):
    """Parses an Equibase CSV and performs bulk ingestion."""
    # Fresh engine per process for safety in parallel execution
    engine = create_engine(DB_URL)
    Session = sessionmaker(bind=engine)
    session = Session()

    print(f"Processing {filepath}...")

    try:
        # Load the mixed-row CSV
        # We use a broad column list and engine='python' for flexibility
        df = pd.read_csv(filepath, header=None, names=[f'f{i}' for i in range(90)], engine='python')

        # Filter R and H records
        r_df = df[df['f0'] == 'R'].copy()
        h_df = df[df['f0'] == 'H'].copy()

        # Ensure ID columns are strings for reliable joining
        for col in ['f1', 'f2', 'f3', 'f4', 'f5']:
            r_df[col] = r_df[col].astype(str)
            h_df[col] = h_df[col].astype(str)

        all_races = []

        for _, r_row in r_df.iterrows():
            race = Race(
                breed_type=r_row['f1'],
                track_code=r_row['f2'],
                date=parse_date(r_row['f3']),
                race_number=int(float(r_row['f4'])) if pd.notnull(r_row['f4']) else 0,
                card_type=r_row['f5'],
                race_type=r_row['f6'],
                purse=float(r_row['f7']) if pd.notnull(r_row['f7']) else 0,
                race_text_1=str(r_row['f8'])[:255] if pd.notnull(r_row['f8']) else None,
                race_text_2=str(r_row['f9'])[:255] if pd.notnull(r_row['f9']) else None,
                race_text_3=str(r_row['f10'])[:255] if pd.notnull(r_row['f10']) else None,
                race_text_4=str(r_row['f11'])[:255] if pd.notnull(r_row['f11']) else None,
                distance=float(r_row['f13']) if pd.notnull(r_row['f13']) else 0,
                distance_unit=r_row['f14'],
                about_distance=r_row['f15'],
                surface=r_row['f16'],
                track_condition=r_row['f18'],
                weather=r_row['f19'],
                fraction_1=str(r_row['f23']) if pd.notnull(r_row['f23']) else None,
                fraction_2=str(r_row['f24']) if pd.notnull(r_row['f24']) else None,
                fraction_3=str(r_row['f25']) if pd.notnull(r_row['f25']) else None,
                fraction_4=str(r_row['f26']) if pd.notnull(r_row['f26']) else None,
                fraction_5=str(r_row['f27']) if pd.notnull(r_row['f27']) else None,
                winning_time=str(r_row['f28']) if pd.notnull(r_row['f28']) else None,
            )

            # FIXED: Join indices corrected. In H records:
            # f1 = Track Code
            # f2 = Date
            # f3 = Race Number
            # f4 = Card Type
            race_entries = h_df[
                (h_df['f1'] == r_row['f2']) &
                (h_df['f2'] == r_row['f3']) &
                (h_df['f3'] == r_row['f4']) &
                (h_df['f4'] == r_row['f5'])
            ]

            for _, e_row in race_entries.iterrows():
                entry = Entry(
                    horse_name=e_row['f7'],
                    horse_weight=int(float(e_row['f8'])) if pd.notnull(e_row['f8']) else None,
                    horse_age=int(float(e_row['f9'])) if pd.notnull(e_row['f9']) else None,
                    horse_sex=e_row['f10'],
                    jockey_name=e_row['f12'],
                    odds=float(e_row['f13']) if pd.notnull(e_row['f13']) else None,
                    program_number=str(e_row['f14']),
                    post_position=int(float(e_row['f15'])) if pd.notnull(e_row['f15']) else None,
                    original_finish=int(float(e_row['f28'])) if pd.notnull(e_row['f28']) else None,
                    lengths_behind_leader=float(e_row['f29']) if pd.notnull(e_row['f29']) else None,
                    official_finish=int(float(e_row['f30'])) if pd.notnull(e_row['f30']) else None,
                    speed_rating=int(float(e_row['f32'])) if pd.notnull(e_row['f32']) else None,
                    trainer_name=e_row['f33'],
                    owner_name=e_row['f34'],
                    race_comments=str(e_row['f35'])[:255] if pd.notnull(e_row['f35']) else None,
                )
                race.entries.append(entry)

            all_races.append(race)

        # Perform bulk session add
        session.add_all(all_races)
        session.commit()
        print(f"Successfully ingested {len(all_races)} races from {filepath}")
    except Exception as e:
        session.rollback()
        print(f"Error processing {filepath}: {e}")
    finally:
        session.close()
        engine.dispose()

def main(directory, workers=4):
    engine = create_engine(DB_URL)
    Base.metadata.create_all(engine)
    engine.dispose()

    csv_files = [os.path.join(directory, f) for f in os.listdir(directory) if f.endswith('.csv')]

    if not csv_files:
        print(f"No CSV files found in {directory}.")
        return

    print(f"Found {len(csv_files)} files. Starting ingestion with {workers} workers...")

    with ProcessPoolExecutor(max_workers=workers) as executor:
        executor.map(process_file, csv_files)

if __name__ == "__main__":
    import sys
    data_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    num_workers = int(sys.argv[2]) if len(sys.argv) > 2 else os.cpu_count() or 1
    main(data_dir, num_workers)

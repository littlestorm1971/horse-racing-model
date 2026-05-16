from sqlalchemy import Column, Integer, String, Numeric, Date, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Race(Base):
    __tablename__ = 'races'

    id = Column(Integer, primary_key=True)

    # Identifying fields
    track_code = Column(String(3), nullable=False)
    date = Column(Date, nullable=False)
    race_number = Column(Integer, nullable=False)
    card_type = Column(String(1), nullable=False) # D=Day, E=Evening

    # Race details
    breed_type = Column(String(2))
    race_type = Column(String(50))
    purse = Column(Numeric(12, 2))
    distance = Column(Numeric(10, 2))
    distance_unit = Column(String(1))
    about_distance = Column(String(1))
    surface = Column(String(1))
    track_condition = Column(String(2))
    weather = Column(String(20))

    # Times and Pace
    winning_time = Column(String(10))
    fraction_1 = Column(String(10))
    fraction_2 = Column(String(10))
    fraction_3 = Column(String(10))
    fraction_4 = Column(String(10))
    fraction_5 = Column(String(10))

    # Text fields
    race_text_1 = Column(String(255))
    race_text_2 = Column(String(255))
    race_text_3 = Column(String(255))
    race_text_4 = Column(String(255))

    # Relationships
    entries = relationship("Entry", back_populates="race", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint('track_code', 'date', 'race_number', 'card_type', name='_race_uc'),
        Index('idx_race_lookup', 'track_code', 'date', 'race_number'),
    )

class Entry(Base):
    __tablename__ = 'entries'

    id = Column(Integer, primary_key=True)
    race_id = Column(Integer, ForeignKey('races.id'), nullable=False)

    # Horse/Person info
    horse_name = Column(String(50), nullable=False)
    horse_age = Column(Integer)
    horse_sex = Column(String(1))
    horse_weight = Column(Integer)
    jockey_name = Column(String(50))
    trainer_name = Column(String(50))
    owner_name = Column(String(100))

    # Race specific for horse
    post_position = Column(Integer)
    program_number = Column(String(5))
    odds = Column(Numeric(10, 2))

    # Performance
    official_finish = Column(Integer)
    original_finish = Column(Integer)
    lengths_behind_leader = Column(Numeric(6, 2))
    speed_rating = Column(Integer)

    # Comments
    race_comments = Column(String(255))

    # Relationship
    race = relationship("Race", back_populates="entries")

    __table_args__ = (
        Index('idx_entry_race_id', 'race_id'),
        Index('idx_entry_horse_name', 'horse_name'),
    )

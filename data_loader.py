"""Data loader service for fetching and persisting JSON data"""
import sys
import json
import requests
from typing import List
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

from configs.database_config import Config
from models.person import Person
from models.person_table import PersonTable, Base

load_dotenv()


class DataLoader:

    JSON_URL = "https://microsoftedge.github.io/Demos/json-dummy-data/64KB.json"

    def __init__(self, config: Config):
        self.config = config
        self.engine = None
        self.Session = None

    def fetch_json_data(self) -> List[dict]:
        try:
            print(f"Fetching data from {self.JSON_URL}...")
            response = requests.get(self.JSON_URL, timeout=30)
            response.raise_for_status()
            data = response.json()
            print(f"Successfully fetched {len(data)} records")
            return data
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}", file=sys.stderr)
            raise
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}", file=sys.stderr)
            raise

    def parse_to_domain_models(self, json_data: List[dict]) -> List[Person]:
        """Map JSON elements to Person domain models"""
        persons = []
        for item in json_data:
            try:
                person = Person(
                    id=item['id'],
                    name=item['name'],
                    language=item['language'],
                    bio=item['bio'],
                    version=str(item['version'])
                )
                persons.append(person)
            except KeyError as e:
                print(
                    f"Warning: Skipping record due to missing field {e}", file=sys.stderr)

        print(f"Parsed {len(persons)} valid records")
        return persons

    def connect_database(self):
        """Establish database connection and create session"""
        try:
            connection_string = self.config.get_connection_string()
            print(
                f"Connecting to database at {self.config.host}:{self.config.port}/{self.config.database}...")

            self.engine = create_engine(
                connection_string,
                pool_pre_ping=True,
                echo=False
            )

            # Test connection
            with self.engine.connect() as conn:
                pass

            self.Session = sessionmaker(bind=self.engine)
            print("Database connection established")

        except Exception as e:
            print(f"Database connection error: {e}", file=sys.stderr)
            raise

    def setup_schema(self):
        """Create tables if they don't exist"""
        try:
            print("Setting up database schema...")
            Base.metadata.create_all(self.engine)
            print("Database schema ready")
        except Exception as e:
            print(f"Error creating schema: {e}", file=sys.stderr)
            raise

    def persist_data(self, persons: List[Person]) -> int:
        """Delete existing data and insert new records"""
        session = self.Session()

        try:
            print("Deleting existing records...")
            deleted_count = session.query(PersonTable).delete()
            print(f"Deleted {deleted_count} existing records")

            # Batch insert new records
            print("Inserting new records...")
            person_records = [
                PersonTable(
                    id=p.id,
                    name=p.name,
                    language=p.language,
                    bio=p.bio,
                    version=p.version
                )
                for p in persons
            ]

            session.bulk_save_objects(person_records)
            session.commit()

            inserted_count = len(person_records)
            print(f"\n✓ Inserted {inserted_count} records into persons")

            return inserted_count

        except Exception as e:
            session.rollback()
            print(f"Error persisting data: {e}", file=sys.stderr)
            raise
        finally:
            session.close()

    def run(self):
        """Execute the complete data loading pipeline"""
        try:
            # Validate configuration
            if not self.config.validate():
                print(
                    "Error: Invalid configuration. Please check your database settings.", file=sys.stderr)
                return 1

            # Step 1: Connect to database FIRST
            self.connect_database()

            # Step 2: Setup schema (create table if doesn't exist)
            self.setup_schema()

            # Step 3: Fetch data from API
            json_data = self.fetch_json_data()

            # Step 4: Parse to domain models
            persons = self.parse_to_domain_models(json_data)

            if not persons:
                print("No valid records to insert", file=sys.stderr)
                return 1

            # Step 5: Persist data (delete old + insert new)
            self.persist_data(persons)

            print("\n✓ Data loading completed successfully!")
            return 0

        except Exception as e:
            print(f"\n✗ Fatal error: {e}", file=sys.stderr)
            return 1


def main():
    """Application entry point"""
    print("=" * 60)
    print("JSON to MySQL Data Loader")
    print("=" * 60)
    print()

    config = Config()
    loader = DataLoader(config)
    exit_code = loader.run()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

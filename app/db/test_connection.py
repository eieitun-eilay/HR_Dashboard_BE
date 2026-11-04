from app.db.database import engine
from app.model import Role, Base


def test_database_connection():
    try:
        # Test database connection
        with engine.connect() as connection:
            print("Database connection successful!")

        # Create database tables
        Base.metadata.create_all(bind=engine)

        print("Database tables created successfully!")

        # Show registered tables
        print("Tables:", Base.metadata.tables.keys())

    except Exception as error:
        print("Database connection failed!")
        print(error)


if __name__ == "__main__":
    test_database_connection()
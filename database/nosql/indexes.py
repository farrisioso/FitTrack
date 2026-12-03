from backend.db import get_mongo_database


def create_indexes():
    db = get_mongo_database()

    try:
        index_name = db.workout_journals.create_index(
            [("user_id", 1), ("date", -1)],
            name="idx_user_date"
        )

        print("Index created:", index_name)

    finally:
        db.client.close()


if __name__ == "__main__":
    create_indexes()
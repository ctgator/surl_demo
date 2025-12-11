import sys
from roback.appconfig import surl_valid_user_groups
from roback.database.database import get_engine, get_session_local
from roback.database.users import User
from passlib.hash import bcrypt

screen = sys.stdout

def loader(numberUsers: int, engine: str):
    sessionLocal = get_session_local(get_engine())
    db = sessionLocal()

    user_records = []
    screen.write("\tcreating user records...includes calls to bcrypt().\n")
    screen.flush()
    for usercounter in range(1, numberUsers + 1):
        password = "pass" + "%04d" % usercounter
        user = {
            "username": "user" + "%04d" % usercounter,
            "groupid": surl_valid_user_groups["user"],
            "password_hash": bcrypt.hash(password),
        }
        user_records.append(user)
    screen.write(f"\tdone creating {numberUsers} user records in {engine}.\n")
    screen.flush()
    user_objects = [User(**user) for user in user_records]
    db.add_all(user_objects)
    db.commit()


if __name__ == "__main__":
    screen.write("Creating Test Users...\n")

    database = "robackdb"
    print(f"\tLoading Users in Database: {database}...")
    loader(10, database)

    screen.write("Test Users Created...\n")

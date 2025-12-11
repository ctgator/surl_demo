import pickle
import sys
from roback.database.otherobjects import NLurls, URLStack
from roback.database.database import get_engine, get_session_local
from random import shuffle
from sqlalchemy import insert
import argparse

screen = sys.stdout


print("\tLoading NLurls Table in Database.")
sessionLocal = get_session_local(get_engine())
db = sessionLocal()

with open(
    "/home/kokomk/Projects/roku/backend/assets/two-word-strings-filtered.pkl", "rb"
) as f:
    bigArray = pickle.load(f)

bigArray_unique = sorted(bigArray)  # assures unique
shuffle(bigArray_unique)  # scramble again

stack = URLStack(db)

eltArray = []

count = 1
screen.write("\t")
for elt in bigArray_unique:
    eltArray.append({"id": count, "url": elt})
    count += 1
    if count % 1000 == 0:
        db.execute(insert(NLurls), eltArray)
        db.commit()
        screen.write(".")
        screen.flush()
        eltArray = []
screen.write("\n")

print("\tMany NLurls added to database.")

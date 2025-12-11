#!/bin/bash

PROJROOTDIR=/home/kokomk/Projects/roku/backend
TOOLSDIR=${PROJROOTDIR}/tools
RESETDIR=${TOOLSDIR}/reset

. ${PROJROOTDIR}/venv/bin/activate

echo "Emptying storage Bucket"
python ${RESETDIR}/10emptyBucket.py
if [ $? -ne 0 ]; then
    echo "Failed to drop database"
    exit 1
fi

echo "Drop Tables"
python ${RESETDIR}/20dropTables.py
if [ $? -ne 0 ]; then
    echo "Failed to create database"
    exit 1
fi

echo "Creating tables"
python ${RESETDIR}/30createTables.py
if [ $? -ne 0 ]; then
    echo "Failed to create tables"
    exit 1
fi

echo "Loading test users"
python ${RESETDIR}/40loadtestusers.py
if [ $? -ne 0 ]; then
    echo "Failed to load test users"
    exit 1
fi

echo "Loading NL urls"
python ${RESETDIR}/50loadNLurls.py
if [ $? -ne 0 ]; then
    echo "Failed to load NL urls"
    exit 1
fi

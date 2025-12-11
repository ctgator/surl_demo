#!/bin/bash
if [ -x /roback/wait-for-it.sh ]; then
    /surlhttp/wait-for-it.sh postgres1:5432 --timeout=10
fi
if [ $? -ne 0 ]; then
    echo "Postgres is not ready yet"
    exit 1
else
    echo "Postgres is ready"
fi

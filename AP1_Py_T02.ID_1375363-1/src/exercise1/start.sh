#! /usr/bin/env bash

rm -rf ./venv
python3 -m venv venv
source venv/bin/activate
pip install "aiohttp>=3.9.0" "prettytable>=3.10.0"

reset

python3 main.py

rm -rf ./venv */__pycache__

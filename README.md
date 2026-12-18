# Ghana Daily Weather Pipeline

A small data pipeline that collects daily weather for Accra, Kumasi, Tamale and Takoradi.

Weather data by [Open-Meteo.com](https://open-meteo.com/).

## Status

Stage 1 of 5 done: extract the last 7 days with retries and save the raw JSON.

## How to run

pip install -r requirements.txt
python main.py
pytest


Cities, weather variables and paths are set in `config.json`
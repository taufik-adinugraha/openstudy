# Presentation only, outside the freeze: the dashboard's hero and the card tile. GNU make reads this file
# first; it includes the frozen Makefile unchanged.
include Makefile

.PHONY: hero tile

hero:
	uv run python pipeline/presentation/hero.py

tile:
	uv run python pipeline/presentation/tile.py

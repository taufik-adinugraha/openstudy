# Outside the freeze: the figures added after the results (they decide nothing), the dashboard's hero, the card
# tile and the province outlines the pages' maps draw. GNU make reads this file first; it includes the frozen Makefile unchanged.
include Makefile

.PHONY: after hero tile geo

after:
	uv run python pipeline/after/after_results.py

hero:
	uv run python pipeline/presentation/hero.py

tile:
	uv run python pipeline/presentation/tile.py

geo:
	uv run python pipeline/presentation/geo.py

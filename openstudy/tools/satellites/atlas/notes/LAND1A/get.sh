#!/bin/bash
# usage: get.sh name url   -> saves page text to pages/name.txt and prints header
export ATLAS_PAGE_CACHE=/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/page-cache
A=$HOME/Documents/MyWork/Demo/demo-lab/openstudy/tools/satellites/atlas
N=/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/notes/LAND1A
mkdir -p $N/pages
python3 -I $A/page_text.py "$2" --all > $N/pages/$1.txt
head -1 $N/pages/$1.txt

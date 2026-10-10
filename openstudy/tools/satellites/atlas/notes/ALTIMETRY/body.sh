#!/bin/zsh
SCR=/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad
ATLAS=$HOME/Documents/MyWork/Demo/demo-lab/openstudy/tools/satellites/atlas
export ATLAS_PAGE_CACHE=$SCR/page-cache
python3 -I $ATLAS/page_text.py "$1" --all | grep -v "^\s*$" | awk 'BEGIN{p=0} /^Altimetry Training$/{p=1;next} /^Timeline Altimetry/{if(p)exit} p{print}' | head -${2:-80}

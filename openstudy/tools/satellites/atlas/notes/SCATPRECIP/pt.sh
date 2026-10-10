#!/bin/zsh
export ATLAS_PAGE_CACHE=/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad/page-cache
exec python3 -I $HOME/Documents/MyWork/Demo/demo-lab/openstudy/tools/satellites/atlas/page_text.py "$@"

#!/bin/bash
# every room's lamps on their own
cd "$(dirname "$0")"
run() { venv/bin/python passes.py lamp "$@" 2>&1 | grep -E "^lamp|Error|error" ; }
for r in living bed1 bed2 bunk; do run lit_$r first_cut; done
run lit_court site ground_cut terrace; run lit_loft loft stairs; for r in bed3 sunken bed4; do run lit_$r ground_cut terrace; done; echo all

#!/bin/bash
# Renders everything into out/, skipping what exists. Order: heroes, sequence (odd frames first), rooms, people, jeep.
cd "$(dirname "$0")"; P="nice -n 10 ./venv/bin/python build.py"
$P hero   --res ${HERO:-1600}  --spp 44
$P seq    --res ${SEQ:-1000}   --spp ${SEQSPP:-18}
$P stack  --res ${STACK:-1100} --spp 28
$P people --res ${PEOPLE:-1100} --spp 28
$P jeep   --spp 96
$P anchors
$P sheet
echo ALL DONE

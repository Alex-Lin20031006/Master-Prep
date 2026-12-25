#!/bin/sh
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
iverilog -g2012 -Wall -s tb_logic -o "$work/tb_logic.vvp" \
  seq1011.sv sat_add8.sv elastic8.sv fifo4x8.sv tb_logic.sv
vvp "$work/tb_logic.vvp"

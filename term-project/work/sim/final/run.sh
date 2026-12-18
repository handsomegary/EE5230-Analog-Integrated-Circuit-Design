#!/bin/bash
# usage: run.sh tb   -> runs tb.sp into out/tb.*
export installdir='C:\synopsys\Hspice_S-2021.09'
mkdir -p out
"C:/synopsys/Hspice_S-2021.09/WIN64/hspice.exe" -i $1.sp -o out/$1 > out/$1.console.txt 2>&1
grep -i "\*\*error" -A3 out/$1.lis | head -12

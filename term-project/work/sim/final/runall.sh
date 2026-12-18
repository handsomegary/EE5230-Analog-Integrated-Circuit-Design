#!/bin/bash
# run every test into out_plot/ with ascii waveforms
export installdir='C:\synopsys\Hspice_S-2021.09'
mkdir -p plotrun out_plot
cp op.sp cic018.l plotrun/
for f in ${@:-1_ac 2_dc 3_cmr 4_psrp 5_psrn 6_closed-ac 7_closed-swing 8_closed-thd 9_closed-stepp 10_closed-stepn 11_closed-cmstep 12_closed-startup}; do
  sed 's/^\.option post /.option post=2 probe /' $f.sp > plotrun/$f.sp
  (cd plotrun && "C:/synopsys/Hspice_S-2021.09/WIN64/hspice.exe" -i $f.sp -o ../out_plot/$f > ../out_plot/$f.console.txt 2>&1)
  e=$(grep -c -i "\*\*error" out_plot/$f.lis); w=$(grep -c -i "\*\*warning" out_plot/$f.lis); c=$(grep -c "job concluded" out_plot/$f.lis)
  echo "$f: errors=$e warnings=$w concluded=$c"
done

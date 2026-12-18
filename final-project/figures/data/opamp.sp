* Two-stage Miller op amp, PMOS input pair, 3.3 V devices (CIC 0.18um N_33 / P_33)
* pins: inp inn out vdd vss
.subckt opamp inp inn out vdd vss
* bias: resistor-referenced PMOS mirror (Iref ~ 20 uA)
RB   nb   vss  112k
MB1  nb   nb   vdd  vdd  P_33 w=10u l=1u m=1
* first stage
M5   tail nb   vdd  vdd  P_33 w=10u l=1u m=5
M1   n1   inn  tail tail P_33 w=20u l=0.5u m=1
M2   n2   inp  tail tail P_33 w=20u l=0.5u m=1
M3   n1   n1   vss  vss  N_33 w=10u l=1u m=1
M4   n2   n1   vss  vss  N_33 w=10u l=1u m=1
* second stage
M6   out  n2   vss  vss  N_33 w=10u l=1u m=6
M7   out  nb   vdd  vdd  P_33 w=10u l=1u m=15
* Miller compensation with nulling resistor
RZ   n2   nz   1k
CC   nz   out  1.5p
.ends opamp

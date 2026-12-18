***********************************************************************
* op.sp : 0.5-V three-stage fully-differential op-amp (CIC 0.18um)
*   - NMOS input pair with split tail + source degeneration (RD)
*   - 2nd stage: non-inverting current-mirror stage
*   - 3rd stage: PMOS common-source driver + NMOS feed-forward sink
*   - nested-Miller compensation (CM1, CM2 + RZ) with feed-forward
*   - all PMOS n-wells forward biased (node nw) to lower |Vth|
*   - resistive CM sense + level shift + degenerated error amplifier (CMFB)
*     controlling the whole 1st-stage PMOS load current
*
* .param vdd=0.5 vss=0 vocm=0.25   (input common mode = 0.36 V)
*
*              non-inverting input
*              |   inverting input
*              |   |   supply
*              |   |   |   gnd
*              |   |   |   |   output positive
*              |   |   |   |   |   output negative
*              |   |   |   |   |   |   output common mode V
*              |   |   |   |   |   |   |
.subckt my_op vip vin vdd vss vop von vocm
* ---------------- bias ----------------
RB    vdd  nb   200k
MB1   nb   nb   vss  vss  N_18  w=20u    l=2u
MB2   pb   nb   vss  vss  N_18  w=20u    l=2u
MB3   pb   pb   vdd  nw   P_18  w=32u    l=0.5u
* n-well bias for forward body bias of all PMOS (nw ~ 70 mV)
RW1   vdd  nw   430k
RW2   nw   vss  70k
* ---------------- 1st stage ----------------
MT1   ta   nb   vss  vss  N_18  w=40u    l=2u    m=2
MT2   tb   nb   vss  vss  N_18  w=40u    l=2u    m=2
RD    ta   tb   8k
M1    o1n  vin  ta   vss  N_18  w=50u    l=2u    m=4
M2    o1p  vip  tb   vss  N_18  w=50u    l=2u    m=4
M3    o1n  cmfb vdd  nw   P_18  w=52u    l=0.5u  m=4
M4    o1p  cmfb vdd  nw   P_18  w=52u    l=0.5u  m=4
* cross-coupled pair: partial cancellation of the 1st-stage output conductance
MX1   o1n  o1p  vss  vss  N_18  w=0.5u   l=4u
MX2   o1p  o1n  vss  vss  N_18  w=0.5u   l=4u
* ---------------- 2nd stage (non-inverting) ----------------
M21P  d2p  o1p  vss  vss  N_18  w=20u    l=1u
M22P  d2p  d2p  vdd  nw   P_18  w=20u    l=0.5u  m=2
M24P  o2p  d2p  vdd  nw   P_18  w=20u    l=0.5u  m=2
M23P  o2p  nb   vss  vss  N_18  w=86u    l=4u
M21N  d2n  o1n  vss  vss  N_18  w=20u    l=1u
M22N  d2n  d2n  vdd  nw   P_18  w=20u    l=0.5u  m=2
M24N  o2n  d2n  vdd  nw   P_18  w=20u    l=0.5u  m=2
M23N  o2n  nb   vss  vss  N_18  w=86u    l=4u
* ---------------- 3rd stage ----------------
M31P  vop  o2p  vdd  nw   P_18  w=80u    l=0.2u  m=6
M32P  vop  o1p  vss  vss  N_18  w=32.5u  l=1u    m=4
M31N  von  o2n  vdd  nw   P_18  w=80u    l=0.2u  m=6
M32N  von  o1n  vss  vss  N_18  w=32.5u  l=1u    m=4
* ---------------- compensation ----------------
CM1P  vop  o1p  2p
CM2P  vop  c2p  0.65p
RZP   c2p  o2p  30k
CM1N  von  o1n  2p
CM2N  von  c2n  0.65p
RZN   c2n  o2n  30k
* ---------------- common-mode feedback ----------------
RS1   vop  s    300k
RS2   von  s    300k
RR    vocm r    150k
ML1   s    pb   vdd  nw   P_18  w=32u    l=0.5u
ML2   r    pb   vdd  nw   P_18  w=32u    l=0.5u
ME0A  ea   nb   vss  vss  N_18  w=20u    l=2u
ME0B  eb   nb   vss  vss  N_18  w=20u    l=2u
REA   ea   eb   180k
ME1   cmfb s    ea   vss  N_18  w=64u    l=1u
ME2   e2   r    eb   vss  N_18  w=64u    l=1u
ME3   cmfb cmfb vdd  nw   P_18  w=50u    l=0.5u
ME4   e2   e2   vdd  nw   P_18  w=50u    l=0.5u
.ends my_op

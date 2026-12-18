* 3_cmr.sp : common-mode gain and CMRR @ 1 kHz
* EE5230 Term Project - 0.5-V three-stage fully-differential op-amp (CIC 0.18um)
.lib 'cic018.l' TT
.temp 25
.option post=0 ingold=2 numdgt=7 measdgt=6
.include 'op.sp'
.param supplyp=0.5    $ positive supply (V)
.param supplyn=0      $ negative supply (V)
.param vocm=0.25      $ output common-mode level (V)
.param comon=0.36     $ op-amp input common-mode level (V)
.param rload=10k cload=10p
vdd  vdd  0 dc supplyp
vss  vss  0 dc supplyn
vocm vocm 0 dc vocm
* instance under test: both inputs driven by the same 1-V ac signal
vinp vinp 0 dc comon ac 1 0
vinn vinn 0 dc comon ac 1 0
xop vinp vinn vdd vss vop von vocm my_op
rload1 vop 0 rload
cload1 vop 0 cload
rload2 von 0 rload
cload2 von 0 cload
* reference instance driven differentially: gives Adm at 1 kHz
vdp  dp 0 dc comon ac 0.5 0
vdn  dn 0 dc comon ac 0.5 180
xdm  dp dn vddq vssq dop don vocm my_op
vddq vddq 0 dc supplyp
vssq vssq 0 dc supplyn
rld1 dop 0 rload
cld1 dop 0 cload
rld2 don 0 rload
cld2 don 0 cload
.ac dec 100 1 1g
.probe ac vdb(vop) vdb(dop,don) v(vop) v(dop) v(don)
.meas ac acm_in_db     find vdb(vop) at=1k
.meas ac adm_1k_in_db  find vdb(dop,don) at=1k
.meas ac adm_dc_in_db  find vdb(dop,don) at=1
.meas ac cmrr_1k       param='adm_1k_in_db-acm_in_db'
.meas ac cmrr_dcgain   param='adm_dc_in_db-acm_in_db'
.end

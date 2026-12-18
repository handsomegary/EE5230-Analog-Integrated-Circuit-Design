* 8_closed-thd.sp : closed-loop total harmonic distortion @ 10 kHz
* EE5230 Term Project - 0.5-V three-stage fully-differential op-amp (CIC 0.18um)
.lib 'cic018.l' TT
.temp 25
.option post=0 ingold=2 numdgt=7 measdgt=6 runlvl=6 accurate delmax=10n reltol=1e-5 abstol=1e-14 vntol=1e-8
.include 'op.sp'
.param supplyp=0.5    $ positive supply (V)
.param supplyn=0      $ negative supply (V)
.param vocm=0.25      $ output common-mode level (V)
.param comon=0.36     $ op-amp input common-mode level (V)
.param rload=10k cload=10p
vdd  vdd  0 dc supplyp
vss  vss  0 dc supplyn
vocm vocm 0 dc vocm
* inverting-type feedback network, R1 = R2 = 20k
.param incm=0.35      $ common-mode level of the input signal sources (V)
.param rfb=20k
.param rlvl=23.3k     $ Ra/Rb to VDD: shifts the virtual-ground CM up to 0.36 V
rtest1 test2 vinn rfb
rtest2 test1 vinp rfb
rtest3 vinn  vop  rfb
rtest4 vinp  von  rfb
ra     vinn  vdd  rlvl
rb     vinp  vdd  rlvl
xop vinp vinn vdd vss vop von vocm my_op
.nodeset v(vop)=vocm v(von)=vocm
rload1 vop 0 rload
cload1 vop 0 cload
rload2 von 0 rload
cload2 von 0 cload
* single-ended output swing = amp (peak-to-peak) = 60% of VDD
* differential output swing  = 2*amp (peak-to-peak)
.param amp=0.3
vt1 test1 0 sin(incm 'amp/2' 10k 0 0 0)
vt2 test2 0 sin(incm 'amp/2' 10k 0 0 180)
.tran 10n 500u sweep amp poi 9 0.30 0.34 0.38 0.40 0.42 0.44 0.45 0.46 0.48
.probe tran v(vop) v(von) v(vop,von) v(test1) v(test2) v(test1,test2)
.four 10k v(vop,von)
.four 10k v(vop)
.meas tran vopmax max v(vop) from=300u to=500u
.meas tran vopmin min v(vop) from=300u to=500u
.meas tran vop_pp param='vopmax-vopmin'
.meas tran vod_pp pp v(vop,von) from=300u to=500u
.end

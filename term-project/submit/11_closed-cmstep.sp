* 11_closed-cmstep.sp : common-mode feedback loop step response (extra check)
* EE5230 Term Project - 0.5-V three-stage fully-differential op-amp (CIC 0.18um)
.lib 'cic018.l' TT
.temp 25
.option post ingold=2 numdgt=7 measdgt=6 runlvl=6 accurate delmax=2n
.include 'op.sp'
.param supplyp=0.5    $ positive supply (V)
.param supplyn=0      $ negative supply (V)
.param vocm=0.25      $ output common-mode level (V)
.param comon=0.36     $ op-amp input common-mode level (V)
.param rload=10k cload=10p
vdd  vdd  0 dc supplyp
vss  vss  0 dc supplyn
* output common-mode reference steps 0.25 -> 0.27 -> 0.25 V
vocm vocm 0 pwl(0 vocm 2u vocm 2.001u 'vocm+0.02' 12u 'vocm+0.02' 12.001u vocm)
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
* differential input held at 0.2 V so that the loop is also exercised off-centre
vt1 test1 0 dc 'incm+0.1'
vt2 test2 0 dc 'incm-0.1'
.tran 1n 22u
.probe tran v(vop) v(von) v(vocm) v(vinp) v(vinn) cmout=par('(v(vop)+v(von))/2') v(vop,von)
.meas tran cm_init  find par('(v(vop)+v(von))/2') at=1.9u
.meas tran cm_final find par('(v(vop)+v(von))/2') at=11.9u
.meas tran cm_peak  max  par('(v(vop)+v(von))/2') from=2u to=12u
.meas tran cm_overshoot_pct param='(cm_peak-cm_final)/(cm_final-cm_init)*100'
.meas tran vod_dev  pp v(vop,von) from=1.9u to=22u
.end

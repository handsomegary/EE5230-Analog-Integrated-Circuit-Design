* 10_closed-stepn.sp : closed-loop negative step (SR-, settling-)
* EE5230 Term Project - 0.5-V three-stage fully-differential op-amp (CIC 0.18um)
.lib 'cic018.l' SF
.temp 25
.option post=0 ingold=2 numdgt=7 measdgt=6 runlvl=6 accurate delmax=1n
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
.param amp='0.6*supplyp'  $ single-ended output step = 60% of VDD
.param td=2u
vt1 test1 0 pwl(0 'incm+amp/2' td 'incm+amp/2' 'td+1n' 'incm-amp/2')
vt2 test2 0 pwl(0 'incm-amp/2' td 'incm-amp/2' 'td+1n' 'incm+amp/2')
.tran 0.5n 20u 0.1u 100u
.probe tran v(vop) v(von) v(vop,von) v(test1) v(test2) v(test1,test2)
* ---- single-ended output v(vop) ----
.meas tran init    find v(vop) at='td-10n'
.meas tran final   find v(vop) at=100u
.meas tran hlimit  param='final+0.001*abs(final-init)'
.meas tran llimit  param='final-0.001*abs(final-init)'
.meas tran htime   when v(vop)=hlimit cross=last
.meas tran ltime   when v(vop)=llimit cross=last
.meas tran neg_settling_h param='htime-td'
.meas tran neg_settling_l param='ltime-td'
.meas tran neg_settling param='max(neg_settling_h,neg_settling_l)'
.meas tran v10     param='init+0.1*(final-init)'
.meas tran v90     param='init+0.9*(final-init)'
.meas tran srn_time trig v(vop) val=v10 fall=1 targ v(vop) val=v90 fall=1
.meas tran srn      param='0.8*abs(final-init)/srn_time'
* ---- differential output v(vop,von) ----
.meas tran initd   find v(vop,von) at='td-10n'
.meas tran finald  find v(vop,von) at=100u
.meas tran srnd_time trig v(vop,von) val='initd+0.1*(finald-initd)' fall=1 targ v(vop,von) val='initd+0.9*(finald-initd)' fall=1
.meas tran srn_diff param='0.8*abs(finald-initd)/srnd_time'
.meas tran overshoot min v(vop) from=td to=20u
.end

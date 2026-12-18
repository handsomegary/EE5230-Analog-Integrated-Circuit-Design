* TB7: process corners (TT, SS, FF, SF, FS) of the required transient test
.lib 'cic018.l' TT
.include 'opamp.sp'
.include 'sampler.sp'
.option post=2 probe nomod measdgt=8 runlvl=6 accurate
.temp 27
vdd  vdd 0 3.3
vcm  vcm 0 1.65
vin  vin 0 sin(1.65 1 100k)
vck  ckin 0 pulse(0 3.3 0 1n 1n 499n 1u)
xs   vin vout x y vcm ckin ck ckb ckd ckdb vdd 0 sampler
cl   vout 0 1p
.ic v(vout)=1.65 v(x)=1.65
.tran 0.1n 30u
.meas tran vin_s0 find v(vin) when v(ck)=1.65 fall=21
.meas tran vo_h0  find v(vout) at=20.99u
.meas tran err0   param='vo_h0-vin_s0'
.meas tran vin_s1 find v(vin) when v(ck)=1.65 fall=22
.meas tran vo_h1  find v(vout) at=21.99u
.meas tran err1   param='vo_h1-vin_s1'
.meas tran vin_s2 find v(vin) when v(ck)=1.65 fall=23
.meas tran vo_h2  find v(vout) at=22.99u
.meas tran err2   param='vo_h2-vin_s2'
.meas tran vin_s3 find v(vin) when v(ck)=1.65 fall=24
.meas tran vo_h3  find v(vout) at=23.99u
.meas tran err3   param='vo_h3-vin_s3'
.meas tran vin_s4 find v(vin) when v(ck)=1.65 fall=25
.meas tran vo_h4  find v(vout) at=24.99u
.meas tran err4   param='vo_h4-vin_s4'
.meas tran vin_s5 find v(vin) when v(ck)=1.65 fall=26
.meas tran vo_h5  find v(vout) at=25.99u
.meas tran err5   param='vo_h5-vin_s5'
.meas tran vin_s6 find v(vin) when v(ck)=1.65 fall=27
.meas tran vo_h6  find v(vout) at=26.99u
.meas tran err6   param='vo_h6-vin_s6'
.meas tran vin_s7 find v(vin) when v(ck)=1.65 fall=28
.meas tran vo_h7  find v(vout) at=27.99u
.meas tran err7   param='vo_h7-vin_s7'
.meas tran vin_s8 find v(vin) when v(ck)=1.65 fall=29
.meas tran vo_h8  find v(vout) at=28.99u
.meas tran err8   param='vo_h8-vin_s8'
.meas tran vin_s9 find v(vin) when v(ck)=1.65 fall=30
.meas tran vo_h9  find v(vout) at=29.99u
.meas tran err9   param='vo_h9-vin_s9'
.meas tran vo_m2  find v(vout) at=22.75u
.meas tran dset2  param='vo_h2-vo_m2'
.meas tran vo_m7  find v(vout) at=27.75u
.meas tran dset7  param='vo_h7-vo_m7'
.meas tran idd_avg avg i(vdd) from=20u to=30u

.alter corner SS
.del lib 'cic018.l' TT
.lib 'cic018.l' SS

.alter corner FF
.del lib 'cic018.l' TT
.lib 'cic018.l' FF

.alter corner SF
.del lib 'cic018.l' TT
.lib 'cic018.l' SF

.alter corner FS
.del lib 'cic018.l' TT
.lib 'cic018.l' FS
.end

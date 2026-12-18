* TB4: unity-gain sampler/buffer, required transient test
* fs = 1 MHz, Vin = 1.65 V + 1 V * sin(2*pi*100 kHz*t), CH = 1 pF, CL = 1 pF
.lib 'cic018.l' TT
.include 'opamp.sp'
.include 'sampler.sp'
.option post=2 probe nomod measdgt=8 runlvl=6 accurate
.temp 27
vdd  vdd 0 3.3
vcm  vcm 0 1.65
vin  vin 0 sin(1.65 1 100k)
* external 1 MHz clock: high (0 - 0.5 us) = sampling phase, low = hold phase
vck  ckin 0 pulse(0 3.3 0 1n 1n 499n 1u)
xs   vin vout x y vcm ckin ck ckb ckd ckdb vdd 0 sampler
cl   vout 0 1p
.ic v(vout)=1.65 v(x)=1.65
.tran 0.1n 30u
.probe tran v(vin) v(y) v(x) v(vout) v(ckin) v(ck) v(ckb) v(ckd) v(ckdb) i(vdd)
* --- sampled input (at the falling edge of ck) and held output (10 ns before the hold phase ends), 3rd input period
.meas tran ts0    when v(ck)=1.65 fall=21
.meas tran vin_s0 find v(vin) when v(ck)=1.65 fall=21
.meas tran vo_h0  find v(vout) at=20.99u
.meas tran err0   param='vo_h0-vin_s0'
.meas tran ts1    when v(ck)=1.65 fall=22
.meas tran vin_s1 find v(vin) when v(ck)=1.65 fall=22
.meas tran vo_h1  find v(vout) at=21.99u
.meas tran err1   param='vo_h1-vin_s1'
.meas tran ts2    when v(ck)=1.65 fall=23
.meas tran vin_s2 find v(vin) when v(ck)=1.65 fall=23
.meas tran vo_h2  find v(vout) at=22.99u
.meas tran err2   param='vo_h2-vin_s2'
.meas tran ts3    when v(ck)=1.65 fall=24
.meas tran vin_s3 find v(vin) when v(ck)=1.65 fall=24
.meas tran vo_h3  find v(vout) at=23.99u
.meas tran err3   param='vo_h3-vin_s3'
.meas tran ts4    when v(ck)=1.65 fall=25
.meas tran vin_s4 find v(vin) when v(ck)=1.65 fall=25
.meas tran vo_h4  find v(vout) at=24.99u
.meas tran err4   param='vo_h4-vin_s4'
.meas tran ts5    when v(ck)=1.65 fall=26
.meas tran vin_s5 find v(vin) when v(ck)=1.65 fall=26
.meas tran vo_h5  find v(vout) at=25.99u
.meas tran err5   param='vo_h5-vin_s5'
.meas tran ts6    when v(ck)=1.65 fall=27
.meas tran vin_s6 find v(vin) when v(ck)=1.65 fall=27
.meas tran vo_h6  find v(vout) at=26.99u
.meas tran err6   param='vo_h6-vin_s6'
.meas tran ts7    when v(ck)=1.65 fall=28
.meas tran vin_s7 find v(vin) when v(ck)=1.65 fall=28
.meas tran vo_h7  find v(vout) at=27.99u
.meas tran err7   param='vo_h7-vin_s7'
.meas tran ts8    when v(ck)=1.65 fall=29
.meas tran vin_s8 find v(vin) when v(ck)=1.65 fall=29
.meas tran vo_h8  find v(vout) at=28.99u
.meas tran err8   param='vo_h8-vin_s8'
.meas tran ts9    when v(ck)=1.65 fall=30
.meas tran vin_s9 find v(vin) when v(ck)=1.65 fall=30
.meas tran vo_h9  find v(vout) at=29.99u
.meas tran err9   param='vo_h9-vin_s9'
* --- hold-phase settling for the largest steps (sample 2: +1 V, sample 7: -1 V)
.meas tran vo_m2  find v(vout) at=22.75u
.meas tran dset2  param='vo_h2-vo_m2'
.meas tran vo_m7  find v(vout) at=27.75u
.meas tran dset7  param='vo_h7-vo_m7'
.meas tran t_rise trig v(vout) val=1.85 td=22.5u rise=1 targ v(vout) val=2.45 td=22.5u rise=1
.meas tran sr_rise param='0.6/t_rise'
.meas tran t_fall trig v(vout) val=1.45 td=27.5u fall=1 targ v(vout) val=0.85 td=27.5u fall=1
.meas tran sr_fall param='0.6/t_fall'
* --- clock non-overlap: S2 off (ck) -> S1 off (ckd) -> S3 on (ckdb)
.meas tran td_s2_s1 trig v(ck) val=1.65 fall=21 targ v(ckd)  val=1.65 fall=21
.meas tran td_s1_s3 trig v(ckd) val=1.65 fall=21 targ v(ckdb) val=1.65 rise=21
.meas tran idd_avg avg i(vdd) from=20u to=30u
.meas tran p_avg param='-3.3*idd_avg'
.end

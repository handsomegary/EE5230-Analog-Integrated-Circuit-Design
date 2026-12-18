* TB9: on-resistance of the MOS switches versus the signal voltage
* a 1 uA test current is forced through each switch (gate at 3.3 V / 0 V = on)
.lib 'cic018.l' TT
.option post=2 probe nomod measdgt=8
.temp 27
.param vs=1.65
vdd vdd 0 3.3
vh  hi  0 3.3
vs  s   0 vs
* S1 transmission gate (N 10u/0.35u, P 30u/0.35u)
MS1N d1 hi s 0   N_33 w=10u l=0.35u
MS1P d1 0  s vdd P_33 w=30u l=0.35u
i1   d1 0 1u
* S3 transmission gate (N 4u/0.35u, P 12u/0.35u)
MS3N d3 hi s 0   N_33 w=4u  l=0.35u
MS3P d3 0  s vdd P_33 w=12u l=0.35u
i3   d3 0 1u
* S2 NMOS (2u/0.35u)
MS2  d2 hi s 0   N_33 w=2u  l=0.35u
i2   d2 0 1u
* reference: NMOS-only and PMOS-only halves of S1
MN   dn hi s 0   N_33 w=10u l=0.35u
in   dn 0 1u
MP   dp 0  s vdd P_33 w=30u l=0.35u
ip   dp 0 1u
.dc vs 0.05 3.25 0.01
.probe dc ron_s1=par('v(s,d1)/1u') ron_s3=par('v(s,d3)/1u') ron_s2=par('v(s,d2)/1u') ron_n=par('v(s,dn)/1u') ron_p=par('v(s,dp)/1u')
.meas dc ron_s1_max max par('v(s,d1)/1u') from=0.65 to=2.65
.meas dc ron_s3_max max par('v(s,d3)/1u') from=0.65 to=2.65
.meas dc ron_s2_vcm find par('v(s,d2)/1u') at=1.65
.meas dc ron_s1_vcm find par('v(s,d1)/1u') at=1.65
.meas dc ron_s3_vcm find par('v(s,d3)/1u') at=1.65
.end

import math,wave,io,struct
def wav(n):
 rate=22050
 freq,length,period,reps=[(630,.58,.65,2),(920,.16,.24,3),(760,.3,.42,4),(1150,.24,.33,10),(875,.45,.54,12)][n-1]
 output=io.BytesIO()
 with wave.open(output,'wb') as w:
  w.setparams((1,2,rate,0,'NONE',''))
  def signal(t):
   x=t%period
   if x>=length:return 0
   env=min(1,x/.012,(length-x)/.04)
   if n<=2:env*=math.exp(-3*x/length)
   f=freq+(int(t/period)%2)*310*(n>=4)
   phase=2*math.pi*(f*x+(320*x*x if n==5 else 0))
   return round(22500*env*(math.sin(phase)+.2*math.sin(phase*2)))
  w.writeframes(b''.join(struct.pack('<h',signal(i/rate)) for i in range(round(rate*period*reps))))
 return output.getvalue()

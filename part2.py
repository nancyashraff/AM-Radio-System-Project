import numpy as np
import matplotlib.pyplot as plt

#sampling param
fs=44100
d=5
t=np.linspace(0,d,int(fs*d),endpoint=False)

#10khz for carrier, and 1k 2k for the two message tones
fc=10000
tone1=1000
tone2=2000

m =np.sin(2*np.pi*tone1*t)+ np.sin(2*np.pi*tone2*t)
m=m/np.max(np.abs(m))

u_val=[0.3,0.5,0.8,1.0,1.2]
eff=[]

print("u     efficiency      note")
print("-" * 38)

for u in u_val:
    
    modulated=(1+u*m) * np.cos(2*np.pi*fc*t)

    Pt= np.mean(modulated**2)
    Pc= np.mean(np.cos(2 * np.pi * fc * t)**2)
    Psb= Pt-Pc
    
    e=(Psb/Pt)*100
    eff.append(e)
    
    note="overmodulation" if u>1 else "-"
    print(f"  {u}    {e:.2f}%          {note}")

    t_axis=t[:500]*1000

    plt.figure()
    plt.plot(t_axis,modulated[:500],color='red')
    plt.axhline(0,color='k',lw=0.8)
    plt.title('u='+str(u) +'  eff='+str(round(e, 1))+'%  ' +note)
    plt.xlabel('time in ms')
    plt.ylabel('amplitude')
    plt.show()

plt.figure()
plt.plot(u_val,eff,'o-',color='navy')
for i in range(len(u_val)):
    plt.text(u_val[i],eff[i]+1.2,str(round(eff[i], 1))+'%',ha='center',fontsize=9)
plt.axvline(1.0,color='red',linestyle='dashed')
plt.xlabel('u')
plt.ylabel('efficiency%')
plt.title('efficiency vs u (DSB-LC)')
plt.show()

c = [0.5,1.0,1.2]
fig,ax = plt.subplots(3,1,figsize=(9, 7))

show=500
time_axis=t[:show]*1000

for i in range(len(c)):
    u=c[i]
    sig=(1+u*m)* np.cos(2*np.pi*fc*t)
    env= 1+u*m

    ax[i].plot(time_axis,sig[:show],color='blue',alpha=0.5,lw=0.8)
    ax[i].plot(time_axis,env[:show],'r',lw=1.5)
    ax[i].plot(time_axis,-env[:show],'r--',lw=1.5)
    ax[i].axhline(0,color='k',lw=0.4)
    
    if u>1:
        ax[i].set_title('u='+str(u)+' overmodulation')
    else:
        ax[i].set_title('u='+str(u))
    
    ax[i].set_xlabel('time(ms)')
    ax[i].set_ylabel('amplitude')

plt.tight_layout()
plt.show()
// Fiamma e fumo in bianco e nero: il fumo scorre attorno a una figura invisibile (ostacolo) e la rivela
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdio.h>
#define W 360
#define H 640
#define I(x,y) ((y)*W+(x))
static float u[W*H],v[W*H],u0[W*H],v0[W*H],T[W*H],D[W*H],s0[W*H],p[W*H],dv[W*H],om[W*H],A[W*H],B[W*H],ob[W*H];static unsigned char S[W*H];
static inline float smp(const float*a,float x,float y){if(x<0)x=0;if(y<0)y=0;if(x>W-1.001f)x=W-1.001f;if(y>H-1.001f)y=H-1.001f;int i=x,j=y;float s=x-i,t=y-j;const float*q=a+I(i,j);return (q[0]*(1-s)+q[1]*s)*(1-t)+(q[W]*(1-s)+q[W+1]*s)*t;}
static void adv(float*d,const float*s,float dt){for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=I(x,y);A[k]=smp(s,x-dt*u0[k],y-dt*v0[k]);}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=I(x,y);B[k]=smp(A,x+dt*u0[k],y+dt*v0[k]);}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=I(x,y);float bx=x-dt*u0[k],by=y-dt*v0[k];int i=bx<0?0:bx>W-2?W-2:(int)bx,j=by<0?0:by>H-2?H-2:(int)by;const float*q=s+I(i,j);float mi=fminf(fminf(q[0],q[1]),fminf(q[W],q[W+1])),ma=fmaxf(fmaxf(q[0],q[1]),fmaxf(q[W],q[W+1])),r=A[k]+.5f*(s[k]-B[k]);d[k]=r<mi?mi:r>ma?ma:r;}}
static float hh(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*1274126177u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static float vn(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;for(int q=0;q<8;q++)r+=hh(i+(q&1),j+((q>>1)&1),k+(q>>2))*((q&1)?a:1-a)*(((q>>1)&1)?b:1-b)*((q>>2)?c:1-c);return r;}
static float io(float t){t=t<0?0:t>1?1:t;return t*t*(3-2*t);}
int main(int c,char**a){int N=atoi(a[1]),ON=atoi(a[2]),VE=atoi(a[3]),OFF=atoi(a[4]),OC=atoi(a[5]);FILE*o=fopen(a[6],"wb");static unsigned char out[W*H*2];float cx=180,cy=462;const int SS=2;float dt=1.f/SS;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float dx=fabsf(x-cx),w=0;    // figura incappucciata: testa a punta, spalle che scendono
   if(y>=128&&y<250){float t=(y-128)/122.f;w=58*powf(sinf(t*1.5708f),.72f);}
   else if(y>=250&&y<440){float t=(y-250)/190.f;w=58+82*powf(t,.62f);if(y>405)w*=sqrtf(fmaxf(0,1-(y-405)/35.f*(y-405)/35.f));}
   ob[I(x,y)]=w>0&&dx<w;S[I(x,y)]=ob[I(x,y)]>0;}
 for(int f=0;f<N;f++){for(int s=0;s<SS;s++){float t=f+s*dt;int fig=t>OFF+4;float VB=6.4f*io((t-OFF-8)/40);
   float acc=t<ON?0:t<OFF?io((t-ON)/14):0,ve=io((t-VE)/45)*(t<OFF)+3.2f*io((t-OFF+9)/6)*(t<OFF+5);
   if(acc>0)for(int y=cy-22;y<cy+10;y++)for(int x=cx-14;x<cx+15;x++){float d=hypotf(x-cx,(y-cy)*.6f);if(d<8.f){int i=I(x,y);T[i]=fmaxf(T[i],acc*(1.05f+.2f*vn(t*.4f,x*.3f,1)));}}
   for(int y=300;y<H;y++)for(int x=0;x<W;x++){int i=I(x,y);if(T[i]>.02f){u[i]+=T[i]*(.13f*ve+.10f*(vn(t*.11f,y*.03f,7)-.5f))*dt;}}
   if(t>OFF-1){float k=t-OFF,am=io(k/6)*(1-io((k-34)/22)),r=4+7*io((k-10)/40);                  // fumo dallo stoppino, poi da tutto il fondo
     for(int y=cy-10;y<cy+16;y++)for(int x=cx-60;x<cx+61;x++){if(x<1||x>W-2)continue;float ax=x-cx-10*sinf(t*.07f)*io((k-20)/50),d=hypotf(ax,(y-cy)*1.6f);if(d<r){int i=I(x,y);float q=am*(.55f+.75f*vn(x*.10f,y*.10f,t*.10f))*(1-.35f*io((t-OC)/60));if(q>D[i])D[i]+=(q-D[i])*.35f;v[i]-=.10f*dt*am;}}
     float g=io((k-22)/60);if(g>0)for(int y=H-26;y<H-2;y++)for(int x=2;x<W-2;x++){int i=I(x,y);float q=g*fmaxf(0,1.55f*vn(x*.030f,y*.02f+t*.07f,t*.020f)-.30f+.5f*(vn(x*.11f,y*.10f+t*.3f,9)-.5f));if(q>D[i])D[i]+=(q-D[i])*.30f;v[i]-=.045f*dt*g;}
   }
   if(t>=OC&&t<OC+5)for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=I(x,y);float dx=x-cx,dy=y-235,d=hypotf(dx,dy)+1;float q=3.0f*expf(-d*d/(2*150*150.f))*dt;u[i]+=dx/d*q;v[i]+=dy/d*q;}
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=I(x,y);v[i]-=(T[i]*.62f+D[i]*.050f)*dt;if(VB>0){v[i]+=(-VB-v[i])*.030f*dt;u[i]*=1-.006f*dt;}u[i]+=.11f*dt*(vn(x*.018f,y*.018f,t*.016f)-.5f)*(D[i]>.02f);u[i]*=.997f;v[i]*=.997f;if(fig&&S[i])u[i]=v[i]=0;}
   if(VB>0)for(int y=H-8;y<H;y++)for(int x=0;x<W;x++)v[I(x,y)]=-VB;
   for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++)om[I(x,y)]=.5f*(v[I(x+1,y)]-v[I(x-1,y)]-u[I(x,y+1)]+u[I(x,y-1)]);
   for(int y=2;y<H-2;y++)for(int x=2;x<W-2;x++){int i=I(x,y);float gx=fabsf(om[i+1])-fabsf(om[i-1]),gy=fabsf(om[i+W])-fabsf(om[i-W]),l=sqrtf(gx*gx+gy*gy)+1e-5f;u[i]+=.13f*dt*(gy/l)*om[i];v[i]-=.13f*dt*(gx/l)*om[i];}
   for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=I(x,y);dv[i]=.5f*(u[i+1]-u[i-1]+v[i+W]-v[i-W]);}
   for(int it=0;it<60;it++)for(int rb=0;rb<2;rb++)for(int y=1;y<H-1;y++)for(int x=1+((y+rb)&1);x<W-1;x+=2){int i=I(x,y);if(fig&&S[i])continue;float P=p[i],a0=fig&&S[i-1]?P:p[i-1],a1=fig&&S[i+1]?P:p[i+1],a2=fig&&S[i-W]?P:p[i-W],a3=fig&&S[i+W]?P:p[i+W];p[i]+=1.70f*(.25f*(a0+a1+a2+a3-dv[i])-P);}
   for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=I(x,y);if(fig&&S[i]){u[i]=v[i]=0;continue;}float P=p[i];u[i]-=.5f*((fig&&S[i+1]?P:p[i+1])-(fig&&S[i-1]?P:p[i-1]));v[i]-=.5f*((fig&&S[i+W]?P:p[i+W])-(fig&&S[i-W]?P:p[i-W]));}
   memcpy(u0,u,sizeof u);memcpy(v0,v,sizeof v);adv(u,u0,dt);adv(v,v0,dt);memcpy(s0,T,sizeof T);adv(T,s0,dt);memcpy(s0,D,sizeof D);adv(D,s0,dt);
   for(int i=0;i<W*H;i++){T[i]=fmaxf(0,T[i]*(1-.030f*dt)-.018f*dt);D[i]*=1-.0040f*dt;if(fig&&S[i])D[i]*=.80f;}
  }
  for(int i=0;i<W*H;i++){out[i]=255*fminf(1,T[i]);out[W*H+i]=255*fminf(1,D[i]);}fwrite(out,1,sizeof out,o);}
 fclose(o);}

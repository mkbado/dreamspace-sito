// Fuoco: fluido 2D con vorticita' + fronte che brucia l'immagine e scopre quella sotto
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdio.h>
#define W 540
#define H 960
#define I(x,y) ((y)*W+(x))
static float u[W*H],v[W*H],u0[W*H],v0[W*H],T[W*H],T0[W*H],F[W*H],F0[W*H],p[W*H],dv[W*H],om[W*H],A[W*H],B[W*H];
static inline float smp(const float*a,float x,float y){if(x<0)x=0;if(y<0)y=0;if(x>W-1.001f)x=W-1.001f;if(y>H-1.001f)y=H-1.001f;int i=x,j=y;float s=x-i,t=y-j;const float*q=a+I(i,j);return (q[0]*(1-s)+q[1]*s)*(1-t)+(q[W]*(1-s)+q[W+1]*s)*t;}
static void adv(float*d,const float*s,float dt){ // MacCormack con limitatore
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=I(x,y);A[k]=smp(s,x-dt*u0[k],y-dt*v0[k]);}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=I(x,y);B[k]=smp(A,x+dt*u0[k],y+dt*v0[k]);}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=I(x,y);float bx=x-dt*u0[k],by=y-dt*v0[k];int i=bx<0?0:bx>W-2?W-2:(int)bx,j=by<0?0:by>H-2?H-2:(int)by;const float*q=s+I(i,j);float mi=fminf(fminf(q[0],q[1]),fminf(q[W],q[W+1])),ma=fmaxf(fmaxf(q[0],q[1]),fmaxf(q[W],q[W+1]));float r=A[k]+.5f*(s[k]-B[k]);d[k]=r<mi?mi:r>ma?ma:r;}}
static unsigned s_=7;static float rf(){s_=s_*1664525u+1013904223u;return (s_>>8)/16777216.f;}
// rumore a valori, 3D, per sorgente e fronte
static float hh(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static float vn(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;for(int q=0;q<8;q++)r+=hh(i+(q&1),j+((q>>1)&1),k+(q>>2))*((q&1)?a:1-a)*(((q>>1)&1)?b:1-b)*((q>>2)?c:1-c);return r;}
static float fb(float x,float y,float z){return .5f*vn(x,y,z)+.27f*vn(x*2.1f,y*2.1f,z*1.7f)+.15f*vn(x*4.3f,y*4.3f,z*2.3f)+.08f*vn(x*8.7f,y*8.7f,z*3.f);}
int main(int c,char**a){float cx=atof(a[1]),cy=atof(a[2]);int N=atoi(a[3]),IG=atoi(a[4]),NB=atoi(a[5]);FILE*o=fopen(a[6],"wb");float yp=atof(a[7]),yi=atof(a[8]);   // lama: dalla guardia yi alla punta yp
 static unsigned char out[W*H*2];const int SS=3;float dt=1.f/SS;
 for(int f=0;f<N;f++){
  for(int s=0;s<SS;s++){float t=f+s*dt;
   float ca=fminf(1,t/(float)IG);ca=ca*ca*(3-2*ca);           // accensione
   float k=(t-IG)/(float)(NB-IG);float R=k<=0?-60:-40+ (k*k*.55f+k*.45f)*1240;   // raggio del fronte
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=I(x,y);float dx=x-cx,dy=y-cy,d=sqrtf(dx*dx+dy*dy)+1e-3f;
     if(k<=0.10f&&d<190){                                      // la lama si accende dalla guardia alla punta, poi carica
       float sa=fminf(1,t/(IG*.5f));sa=sa*sa*(3-2*sa);float yt=yi+(yp-yi)*sa,yc=y<yt?yt:y>yi?yi:y,ds=hypotf(dx,y-yc);float ch=fmaxf(0,(t-IG*.5f)/(IG*.5f));float r0=6+7*sa+9*ch*ch;
       float q=expf(-ds*ds/(r0*r0))*(.30f+1.5f*fb(x*.05f,y*.05f+t*.06f,t*.16f))+expf(-ds*ds/16)*.9f;if(q>.2f){float z=q*fminf(1,.35f+ca)*1.2f;if(z>T[i])T[i]+=(z-T[i])*.5f;if(z>F[i])F[i]+=(z-F[i])*.5f;}
       float g=expf(-ds*ds/(2*30*30))*ch;u[i]+=(-dy/d)*g*.30f*dt*3-dx/d*g*.25f*dt;v[i]+=(dx/d)*g*.30f*dt*3;}
     if(k>0){float n=fb(x*.012f,y*.012f,3+t*.006f)*2-1;float e=R-(d+n*150);                       // >0: gia' bruciato
       if(e>-26&&e<30){float z=(e<0?1+e/26:1-e/30*.7f)*(.55f+.8f*fb(x*.035f,y*.035f,t*.10f));z*=1.35f;if(z>T[i])T[i]+=(z-T[i])*.6f;if(z>F[i])F[i]+=(z-F[i])*.55f;u[i]+=dx/d*1.5f*dt;v[i]+=dy/d*1.2f*dt;}}
   }
   float k0=k;
   for(int i=0;i<W*H;i++){v[i]-=T[i]*(k<0?.34f:.62f)*dt;u[i]*=.9965f;v[i]*=.9965f;}
   for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++)om[I(x,y)]=.5f*(v[I(x+1,y)]-v[I(x-1,y)]-u[I(x,y+1)]+u[I(x,y-1)]);
   for(int y=2;y<H-2;y++)for(int x=2;x<W-2;x++){int i=I(x,y);float gx=fabsf(om[i+1])-fabsf(om[i-1]),gy=fabsf(om[i+W])-fabsf(om[i-W]),l=sqrtf(gx*gx+gy*gy)+1e-5f;u[i]+=.34f*dt*(gy/l)*om[i];v[i]-=.34f*dt*(gx/l)*om[i];}
   for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=I(x,y);dv[i]=.5f*(u[i+1]-u[i-1]+v[i+W]-v[i-W])-T[i]*.030f;}   // il calore espande
   for(int it=0;it<46;it++)for(int rb=0;rb<2;rb++)for(int y=1;y<H-1;y++)for(int x=1+((y+rb)&1);x<W-1;x+=2){int i=I(x,y);float n=.25f*(p[i-1]+p[i+1]+p[i-W]+p[i+W]-dv[i]);p[i]+=1.72f*(n-p[i]);}
   for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=I(x,y);u[i]-=.5f*(p[i+1]-p[i-1]);v[i]-=.5f*(p[i+W]-p[i-W]);}
   memcpy(u0,u,sizeof u);memcpy(v0,v,sizeof v);memcpy(T0,T,sizeof T);memcpy(F0,F,sizeof F);
   adv(u,u0,dt);adv(v,v0,dt);adv(T,T0,dt);adv(F,F0,dt);
   for(int i=0;i<W*H;i++){T[i]=fmaxf(0,T[i]*(1-(k0<0?.12f:.050f)*dt)-(k0<0?.03f:.011f)*dt);F[i]*=1-.030f*dt;}
  }
  float t=f+1,k=(t-IG)/(float)(NB-IG),R=k<=0?-60:-40+(k*k*.55f+k*.45f)*1240;
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=I(x,y);out[i]=(unsigned char)(255*fminf(1,T[i]/1.4f));float dx=x-cx,dy=y-cy,n=fb(x*.012f,y*.012f,3+t*.006f)*2-1;float e=k<=0?-99:R-(sqrtf(dx*dx+dy*dy)+n*150);e=.5f+e/14;out[W*H+i]=(unsigned char)(255*(e<0?0:e>1?1:e));}
  for(int y=H-10;y<H;y++)for(int x=0;x<W;x++)out[I(x,y)]=out[I(x,H-11-(y-H+10))];
  fwrite(out,1,sizeof out,o);}
 fclose(o);}

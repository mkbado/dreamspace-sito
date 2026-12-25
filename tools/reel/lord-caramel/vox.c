#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
static int X,Y,Z;static u8*V;static u8*DF;static float*NR;static u8*AO;
#define I(x,y,z) (((z)*Y+(y))*X+(x))
#define IN(x,y,z) ((unsigned)(x)<(unsigned)X&&(unsigned)(y)<(unsigned)Y&&(unsigned)(z)<(unsigned)Z)
static int occ(int x,int y,int z){return IN(x,y,z)&&V[I(x,y,z)*4+3];}
void init(u8*v,int x,int y,int z){X=x;Y=y;Z=z;V=v;int n=X*Y*Z;DF=malloc(n);NR=calloc(n*3,4);AO=malloc(n*6);
 for(int i=0;i<n;i++)DF[i]=V[i*4+3]?0:20;
 for(int p=1;p<20;p++)for(int c=0;c<Z;c++)for(int b=0;b<Y;b++)for(int a=0;a<X;a++){int i=I(a,b,c);if(DF[i]!=20)continue;
  for(int k=-1;k<=1;k++)for(int j=-1;j<=1;j++)for(int l=-1;l<=1;l++)if(IN(a+l,b+j,c+k)&&DF[I(a+l,b+j,c+k)]==p-1){DF[i]=p;goto ok;}ok:;}
 int D[6][3]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
 for(int c=0;c<Z;c++)for(int b=0;b<Y;b++)for(int a=0;a<X;a++){int i=I(a,b,c);if(!V[i*4+3])continue;float g[3]={0,0,0};
  for(int k=-2;k<=2;k++)for(int j=-2;j<=2;j++)for(int l=-2;l<=2;l++)if(!occ(a+l,b+j,c+k)){float w=1.f/(1+l*l+j*j+k*k);g[0]+=l*w;g[1]+=j*w;g[2]+=k*w;}
  float m=sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-6f;for(int q=0;q<3;q++)NR[i*3+q]=g[q]/m;
  for(int f=0;f<6;f++){float s=0,t=0;for(int k=-4;k<=4;k++)for(int j=-4;j<=4;j++)for(int l=-4;l<=4;l++){int d=l*D[f][0]+j*D[f][1]+k*D[f][2];int r=l*l+j*j+k*k;if(d<1||r>18)continue;float w=d/(float)(r*sqrtf(r));t+=w;if(occ(a+l,b+j,c+k))s+=w;}
   AO[i*6+f]=(u8)(255*(1-fminf(1,1.35f*s/t)));}}}
// raggio nello spazio dei voxel; ritorna t, voxel e faccia
static int cast(float*o,float*d,float*tt,int*h,int*face){float t0=0,t1=1e9;int fa=0;int L[3]={X,Y,Z};
 for(int i=0;i<3;i++){if(fabsf(d[i])<1e-9f){if(o[i]<0||o[i]>=L[i])return 0;continue;}float a=(0-o[i])/d[i],b=(L[i]-o[i])/d[i];if(a>b){float q=a;a=b;b=q;}if(a>t0){t0=a;fa=i*2+(d[i]>0);}if(b<t1)t1=b;}
 if(t0>=t1)return 0;float t=t0+1e-4f;
 int p[3];
 for(int n=0;n<900;n++){if(t>=t1)return 0;for(int i=0;i<3;i++){p[i]=(int)floorf(o[i]+d[i]*t);if(p[i]<0)p[i]=0;if(p[i]>=L[i])p[i]=L[i]-1;}
  int s=DF[I(p[0],p[1],p[2])];if(!s){*tt=t;h[0]=p[0];h[1]=p[1];h[2]=p[2];*face=fa;return 1;}
  float b=1e9;for(int i=0;i<3;i++){if(fabsf(d[i])<1e-9f)continue;float e=d[i]>0?p[i]+s:p[i]+1-s;float q=(e-o[i])/d[i];if(q<b){b=q;fa=i*2+(d[i]>0);}}
  t=(b>t?b:t)+1e-4f;}return 0;}
// A: voxel->mondo, B: inversa, O: origine mondo
void render(const float*A,const float*B,const float*O,const float*cp,const float*M,float F,int x0,int y0,int w,int h,int ss,const float*L,float gz,u8*out){
 float o[3],l[3];for(int i=0;i<3;i++){o[i]=l[i]=0;for(int j=0;j<3;j++){o[i]+=B[i*3+j]*(cp[j]-O[j]);l[i]+=B[i*3+j]*L[j];}}
 float LN=0;for(int i=0;i<3;i++)LN+=l[i]*l[i];LN=sqrtf(LN);float ln[3]={l[0]/LN,l[1]/LN,l[2]/LN};
 float vv[3]={-cp[0],-cp[1],0};(void)vv;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float r=0,g=0,b=0,a=0;
  for(int s=0;s<ss*ss;s++){float px=(x0+x+(s%ss+.5f)/ss-540)/F,py=(y0+y+(s/ss+.5f)/ss-960)/F;float W[3],d[3];
   for(int i=0;i<3;i++)W[i]=M[i]*px+M[3+i]*py+M[6+i];for(int i=0;i<3;i++)d[i]=B[i*3]*W[0]+B[i*3+1]*W[1]+B[i*3+2]*W[2];
   float t;int H[3],f;
   if(cast(o,d,&t,H,&f)){int i=I(H[0],H[1],H[2]);float N[3]={0,0,0};N[f/2]=(f&1)?-1:1;int fi=(f/2)*2+((f&1)?1:0);
    float ao=AO[i*6+fi]/255.f;float n[3],m=0;for(int q=0;q<3;q++){n[q]=.45f*N[q]+.75f*NR[i*3+q];m+=n[q]*n[q];}m=sqrtf(m);float dl=0;for(int q=0;q<3;q++)dl+=n[q]/m*ln[q];
    float sh=1;if(dl>0){float p[3];for(int q=0;q<3;q++)p[q]=o[q]+d[q]*t+N[q]*.6f+NR[i*3+q]*.8f;float t2;int H2[3],f2;if(cast(p,ln,&t2,H2,&f2))sh=.25f;}
    // luce principale calda, riflesso freddo dal tavolo, bordo rosa da dietro
    float am=.33f+.38f*ao,di=dl>0?dl*sh*.60f:0;float ri=-(n[0]/m*ln[0]+n[2]/m*ln[2]);ri=ri>0?ri*ri*.22f*ao:0;
    float hv[3],hm=0,dn=0;for(int q=0;q<3;q++)dn+=d[q]*d[q];dn=sqrtf(dn);for(int q=0;q<3;q++){hv[q]=ln[q]-d[q]/dn;hm+=hv[q]*hv[q];}hm=sqrtf(hm);float sp=0;for(int q=0;q<3;q++)sp+=n[q]/m*hv[q]/hm;sp=sp>0?powf(sp,26)*.22f*sh:0;
    u8*c=V+i*4;float gl=c[3]==254?1.25f:0;
    r+=fminf(255,c[0]*(gl?gl:am*.96f+di*1.06f)+ri*255+sp*255);g+=fminf(255,c[1]*(gl?gl:am*.94f+di)+ri*120+sp*245);b+=fminf(255,c[2]*(gl?gl:am*1.12f+di*.92f)+ri*190+sp*230);a+=1;
   }else if(W[2]<-1e-6f){float tg=(gz-cp[2])/W[2];float P[3]={cp[0]+W[0]*tg-O[0],cp[1]+W[1]*tg-O[1],gz-O[2]},p[3];for(int i=0;i<3;i++)p[i]=B[i*3]*P[0]+B[i*3+1]*P[1]+B[i*3+2]*P[2]+ln[i]*.01f;float t2;int H2[3],f2;
    if(tg>0&&cast(p,ln,&t2,H2,&f2)){float k=.55f;r+=6*k;g+=5*k;b+=22*k;a+=k;}}
  }
  u8*q=out+(y*w+x)*4;float n=ss*ss;if(a>0){q[0]=(u8)(r/a+.5f>255?255:r/a+.5f);q[1]=(u8)(g/a+.5f>255?255:g/a+.5f);q[2]=(u8)(b/a+.5f>255?255:b/a+.5f);q[3]=(u8)(255*a/n+.5f);}else q[0]=q[1]=q[2]=q[3]=0;}
}

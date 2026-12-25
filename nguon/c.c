#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
static inline uint32_t h3(int x,int y,int z,int s){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;return h^(h>>13);}
static inline float r3(int x,int y,int z,int s){return (h3(x,y,z,s)&0xffffff)/16777215.f;}
static inline float vn(float x,float y,float z,int s){int a=floorf(x),b=floorf(y),c=floorf(z);x-=a;y-=b;z-=c;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define L(a,b,t) ((a)+((b)-(a))*(t))
 return L(L(L(r3(a,b,c,s),r3(a+1,b,c,s),x),L(r3(a,b+1,c,s),r3(a+1,b+1,c,s),x),y),L(L(r3(a,b,c+1,s),r3(a+1,b,c+1,s),x),L(r3(a,b+1,c+1,s),r3(a+1,b+1,c+1,s),x),y),z);}
void fbm(const float*p,long n,float f,int oct,int s,int ridged,float*o){
#pragma omp parallel for
 for(long i=0;i<n;i++){float a=.5,F=f,v=0,t=0;for(int k=0;k<oct;k++){float q=vn(p[3*i]*F,p[3*i+1]*F,p[3*i+2]*F,s+k);if(ridged)q=1-fabsf(2*q-1);v+=a*q;t+=a;a*=.5;F*=2.03;}o[i]=v/t;}}
void worley(const float*p,long n,float f,int s,float*o1,float*o2){
#pragma omp parallel for
 for(long i=0;i<n;i++){float x=p[3*i]*f,y=p[3*i+1]*f,z=p[3*i+2]*f;int a=floorf(x),b=floorf(y),c=floorf(z);float d1=9,d2=9;
 for(int u=-1;u<2;u++)for(int v=-1;v<2;v++)for(int w=-1;w<2;w++){float X=a+u+r3(a+u,b+v,c+w,s)-x,Y=b+v+r3(a+u,b+v,c+w,s+1)-y,Z=c+w+r3(a+u,b+v,c+w,s+2)-z,d=X*X+Y*Y+Z*Z;if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}
 o1[i]=sqrtf(d1);o2[i]=sqrtf(d2);}}
/* uv: nt*3*2 , at: nt*3*K , out H*W*K, mask */
void raster(const float*uv,const float*at,long nt,int K,int W,int H,float*out,uint8_t*m){
 for(long t=0;t<nt;t++){const float*u=uv+6*t;float x0=u[0]*W,y0=(1-u[1])*H,x1=u[2]*W,y1=(1-u[3])*H,x2=u[4]*W,y2=(1-u[5])*H;
  float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-9)continue;
  int a=floorf(fminf(x0,fminf(x1,x2))-1),b=ceilf(fmaxf(x0,fmaxf(x1,x2))+1),c=floorf(fminf(y0,fminf(y1,y2))-1),e=ceilf(fmaxf(y0,fmaxf(y1,y2))+1);
  if(a<0)a=0;if(c<0)c=0;if(b>W-1)b=W-1;if(e>H-1)e=H-1;
  for(int y=c;y<=e;y++)for(int x=a;x<=b;x++){float px=x+.5f-x0,py=y+.5f-y0;float w1=(px*(y2-y0)-(x2-x0)*py)/d,w2=((x1-x0)*py-px*(y1-y0))/d,w0=1-w1-w2;
   if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
   long q=(long)y*W+x;m[q]=1;for(int k=0;k<K;k++)out[q*K+k]=w0*at[(3*t)*K+k]+w1*at[(3*t+1)*K+k]+w2*at[(3*t+2)*K+k];}}}
void dilate(float*o,uint8_t*m,int K,int W,int H,int it){uint8_t*n=malloc((long)W*H);
 for(int q=0;q<it;q++){memcpy(n,m,(long)W*H);for(int y=0;y<H;y++)for(int x=0;x<W;x++){long i=(long)y*W+x;if(m[i])continue;
  for(int k=0;k<8;k++){static const int dx[]={1,-1,0,0,1,1,-1,-1},dy[]={0,0,1,-1,1,-1,1,-1};int X=x+dx[k],Y=y+dy[k];if(X<0||Y<0||X>=W||Y>=H)continue;long j=(long)Y*W+X;if(m[j]){memcpy(o+i*K,o+j*K,K*4);n[i]=1;break;}}}
  memcpy(m,n,(long)W*H);}free(n);}

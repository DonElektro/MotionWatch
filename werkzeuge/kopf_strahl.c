/* Strahlen gegen ein Dreiecksnetz (koepfe_paket.py): Umgebungsverdeckung (AO) und Abstände. gcc -O3 -march=native -ffast-math -shared -fPIC */
#include <math.h>
#include <stdlib.h>
static float hit(const float*t,int nt,const float*o,const float*d,float mx){
  float best=mx;
  for(int i=0;i<nt;i++){const float*a=t+9*i;
    float e1x=a[3],e1y=a[4],e1z=a[5],e2x=a[6],e2y=a[7],e2z=a[8];
    float px=d[1]*e2z-d[2]*e2y,py=d[2]*e2x-d[0]*e2z,pz=d[0]*e2y-d[1]*e2x;
    float det=e1x*px+e1y*py+e1z*pz; float inv=1.f/(fabsf(det)<1e-14f?1e-14f:det);
    float tx=o[0]-a[0],ty=o[1]-a[1],tz=o[2]-a[2];
    float u=(tx*px+ty*py+tz*pz)*inv;
    float qx=ty*e1z-tz*e1y,qy=tz*e1x-tx*e1z,qz=tx*e1y-ty*e1x;
    float v=(d[0]*qx+d[1]*qy+d[2]*qz)*inv;
    float s=(e2x*qx+e2y*qy+e2z*qz)*inv;
    best=(u>=0&&v>=0&&u+v<=1&&s>1e-5f&&s<best)?s:best;}
  return best;}
/* t: nt*9 (a, b-a, c-a) */
void strahlen(const float*t,int nt,const float*o,const float*d,int n,float mx,float*out){for(int i=0;i<n;i++)out[i]=hit(t,nt,o+3*i,d+3*i,mx);}
void ao(const float*t,int nt,const float*p,const float*nn,int n,int ns,float mx,float*out){
  float*sel=malloc(sizeof(float)*9*nt);
  for(int i=0;i<n;i++){const float*P=p+3*i,*N=nn+3*i;int m=0;
    for(int j=0;j<nt;j++){const float*a=t+9*j;float cx=a[0]+(a[3]+a[6])/3-P[0],cy=a[1]+(a[4]+a[7])/3-P[1],cz=a[2]+(a[5]+a[8])/3-P[2];
      if(cx*cx+cy*cy+cz*cz<(mx+.02f)*(mx+.02f)&&cx*N[0]+cy*N[1]+cz*N[2]>-.01f){for(int k=0;k<9;k++)sel[9*m+k]=a[k];m++;}}
    float tx=fabsf(N[0])>.9f?0:1,ty=fabsf(N[0])>.9f?1:0;
    float bx=N[1]*0-N[2]*ty,by=N[2]*tx-N[0]*0,bz=N[0]*ty-N[1]*tx;float l=1/sqrtf(bx*bx+by*by+bz*bz);bx*=l;by*=l;bz*=l;
    float cx=N[1]*bz-N[2]*by,cy=N[2]*bx-N[0]*bz,cz=N[0]*by-N[1]*bx;
    float o[3]={P[0]+N[0]*4e-4f,P[1]+N[1]*4e-4f,P[2]+N[2]*4e-4f},s=0;
    for(int j=0;j<ns;j++){float u=(j+.5f)/ns,a=j*2.39996323f,r=sqrtf(u),z=sqrtf(1-u),x=r*cosf(a),y=r*sinf(a);
      float d[3]={x*bx+y*cx+z*N[0],x*by+y*cy+z*N[1],x*bz+y*cz+z*N[2]};
      float h=hit(sel,m,o,d,mx)/mx; s+=sqrtf(h);}
    out[i]=s/ns;}
  free(sel);}

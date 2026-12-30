#include <cmath>
#include <cstdint>
#include <algorithm>
using namespace std;
extern "C" void water(uint32_t *p, int w, int h, double t, float horiz, float scale){
 // Travelling gravity wave components advect projected crests through the lower scene.
 const float unit=w/540.f;
 int top=round(horiz*unit);
 for(int j=h-1;j>=top;j--){
   float dep=(j-top)*1.f/(h-top);
   float dyn=dep*(2-dep)*scale*unit;
   float ph=27*log(dep+.15f);
   float sy=sin(ph+t*3.1),sz=sin(.44*ph-1.6*t);
   float k1=.021/unit/(dep+.37), k2=.012/unit/(dep+.44);
   float a=sin(.75f*ph+t*1.83),b=cos(.75f*ph+t*1.83),c=sin(ph*.31-t*1.3),d=cos(ph*.31-t*1.3);
   float X=sin(k1),Y=cos(k1),Z=sin(k2),Q=cos(k2);
   for(int i=0;i<w;i++){
     float aa=a*Y+b*X; b=b*Y-a*X; a=aa;
     float cc=c*Q+d*Z; d=d*Q-c*Z; c=cc;
     int iy=max(top,min(h-1,j+int(dyn*(3*sy+4*a+5*c+3*sz))));
     int ix=max(0,min(w-1,i+int(dyn*(4*b+8*sy+3*d))));
     p[j*w+i]=p[w*h+iy*w+ix];
   }
 }
}

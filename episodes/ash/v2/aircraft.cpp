// Right-handed aircraft coordinates in metres: x nose, y port, z up.
// A single pinhole projection and a depth buffer for every shot including passenger POV.
#include <cstdint>
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstring>
using std::min;using std::max;
constexpr float tau=6.28318530718f;
struct V{
 float x,y,z;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(float s)const{return{x*s,y*s,z*s};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1.f/sqrtf(max(1.e-10f,dot(*this))));}
};
V rgb(unsigned x){return{float((x>>16)&255),float((x>>8)&255),float(x&255)};}
float sat(float v){return max(0.f,min(1.f,v));}
uint32_t pack(V v){return 0xff000000|(int(max(0.f,min(255.f,v.x)))<<16)|(int(max(0.f,min(255.f,v.y)))<<8)|int(max(0.f,min(255.f,v.z)));}
struct Vert{V p,c;};
struct Scene{
 int w,h;uint32_t* pixels;std::vector<float> depth;
 V eye,right,up,fwd;float lens,cx,cy,sec,blue,gear,run;
 V light={.37f,.54f,.755f},rim={-.36f,-.79f,.49f};
 V project(V a){
  V d=a-eye;float z=d.dot(fwd);
  if(z<.13f)return{0,0,-1};
  return {cx+lens*d.dot(right)/z,cy-lens*d.dot(up)/z,1.f/z};
 }
 V shade(V p,V n,int c,float k=1){
  if(c<0)return rgb(-c)*k;
  V v=(eye-p).unit();n=n.unit();
  float sun=max(0.f,n.dot(light)),sky=.5f+.5f*n.z;
  float edge=powf(1-fabsf(std::clamp(v.dot(n),-1.f,1.f)),3);
  float spot=powf(max(0.f,n.dot((v+light).unit())),50);
  float cool=powf(max(0.f,n.dot((v+rim).unit())),29);
  V base=rgb(c);
  V a={base.x*(.092f+.23f*sky+.60f*sun),base.y*(.15f+.32f*sky+.5f*sun),base.z*(.32f+.4f*sky+.29f*sun)};
  float spec=c==0x101626?.22f:1;
  return (a+V{97,159,230}*(edge*(.23f+.62f*sky))+V{155,157,138}*(spot*spec)+V{76,140,214}*(cool*spec))*k;
 }
 Vert vertex(V p,V n,int c,float k=1){return{project(p),shade(p,n,c,k)};}
 void tri(Vert a,Vert b,Vert c){
  V A=a.p,B=b.p,C=c.p;
  if(min(A.z,min(B.z,C.z))<0)return;
  int i0=max(0,int(min(A.x,min(B.x,C.x)))),i1=min(w-1,int(max(A.x,max(B.x,C.x))));
  int j0=max(0,int(min(A.y,min(B.y,C.y)))),j1=min(h-1,int(max(A.y,max(B.y,C.y))));
  if(i0>i1||j0>j1)return;
  float ax=B.x-A.x,ay=B.y-A.y,bx=C.x-A.x,by=C.y-A.y;
  float area=ax*by-ay*bx;if(fabsf(area)<1.e-5f)return;
  float ux=by/area,uy=-bx/area,vx=-ay/area,vy=ax/area;
  for(int j=j0;j<=j1;++j){
   float dy=j+.5f-A.y;
   for(int i=i0;i<=i1;++i){
    float dx=i+.5f-A.x;
    float u=ux*dx+uy*dy,v=vx*dx+vy*dy;
    if(u<-.00001f||v<-.00001f||u+v>1.00001f)continue;
    int idx=j*w+i;
    float s=(1-u-v)*A.z,t=u*B.z,r=v*C.z,z=s+t+r;
    if(z<depth[idx])continue;
    depth[idx]=z;
    pixels[idx]=pack((a.c*s+b.c*t+c.c*r)*(1.f/z));
   }
  }
 }
 void quad(Vert a,Vert b,Vert c,Vert d){tri(a,b,c);tri(c,d,a);}
 void panel(V a,V b,V c,V d,int color,V normal={0,0,0}){
  if(normal.dot(normal)<.01f){normal=(b-a).cross(c-a).unit();if((eye-a).dot(normal)<0)normal=normal*-1;}
  quad(vertex(a,normal,color),vertex(b,normal,color),vertex(c,normal,color),vertex(d,normal,color));
 }
 void rod(V a,V b,float r,int col,int N=8){
  V axis=(b-a).unit(),u=axis.cross(fabsf(axis.z)<.92f?V{0,0,1}:V{0,1,0}).unit(),v=u.cross(axis);
  for(int i=0;i<N;i++){
   float m=i*tau/N,n=(i+1)*tau/N;
   V s=u*cosf(m)+v*sinf(m),t=u*cosf(n)+v*sinf(n);
   quad(vertex(a+s*r,s,col),vertex(a+t*r,t,col),vertex(b+t*r,t,col),vertex(b+s*r,s,col));
  }
 }
 void band(V o,float x,float r,float X,float R,int col,float k=1,int count=64){
  float dx=x-X,dr=r-R;
  auto p=[&](float a,float u,float radius){
   float ca=cosf(a),sa=sinf(a);
   return vertex(o+V{u,radius*ca,radius*sa},V{-dr,dx*ca,dx*sa},col,k);
  };
  auto a=p(0,x,r),b=p(0,X,R);
  for(int i=1;i<=count;i++){
   float w=tau*i/count;auto c=p(w,X,R),d=p(w,x,r);quad(a,b,c,d);a=d;b=c;
  }
 }
 static V pod(float side,int id){return id?V{-1.1f,side*20.8f,-1.7f}:V{6.5f,side*11.05f,-2.67f};}
 void turbine(float side,int id,float spin){
  V o=pod(side,id);
  const int lip=0xcdd4df,body=0x5169a1;
  // concentric section sweeps. The intake lip is at the highest x. The nozzle is aft.
  band(o,-.44f,1.26f,-.76f,1.22f,0x243249,.5);
  band(o,-.03f,1.32f,-.45f,1.26f,0x9dadc7,.68);
  band(o,.02f,1.38f,-.03f,1.32f,lip);
  band(o,.02f,1.38f,-.08f,1.455f,0xffffff);
  band(o,-.08f,1.455f,-.41f,1.5f,lip);
  band(o,-.41f,1.5f,-3.04f,1.47f,body);
  band(o,-3.04f,1.47f,-3.54f,1.41f,0x8497a7);
  band(o,-3.54f,1.41f,-3.58f,1.06f,0x202235);
  band(o,-3.2f,1.04f,-4.88f,.94f,0x606580);
  band(o,-4.88f,.94f,-5.24f,.88f,0xb6b8bf);
  band(o,-5.24f,.88f,-5.27f,.53f,-0x070b16);
  band(o,-5.29f,.54f,-5.86f,.22f,0x655b67);
  band(o,-5.86f,.22f,-5.91f,.01f,0x2b2c37);
  for(int j=0;j<4;j++)band(o,-.52f-j*.76f,1.504f-j*.007f,-.55f-j*.76f,1.504f-j*.007f,0x12162a);
  float z=id?1.24f:1.16f;
  auto h=[&](float x,float a,float b){return o+V{x,a,b};};
  for(float a:{-.18f,.18f}){
   panel(h(-.94f,a,1.28f),h(-4.65f,a,z+1.53f),h(-7.3f,a,z+1.37f),h(-4.05f,a,.79f),0xc1cfdb);
   panel(h(-1.55f,a,1.5f),h(-4.3f,a,z+1.31f),h(-5.3f,a,z+1.28f),h(-4.05f,a,1.07f),0x526286);
  }
  panel(h(-.94f,-.18f,1.28f),h(-.94f,.18f,1.28f),h(-4.65f,.18f,z+1.53f),h(-4.65f,-.18f,z+1.53f),0xd6e8ed);
  band(o,-.75f,1.28f,-.76f,0,-0x050a14);
  float pow=blue*(.85f+.14f*sinf(sec*42+id));
  for(int j=0;j<32;j++){
   float a=tau*j/32+spin+.14f*id;
   auto f=[&](float r,float delta,float shift){return h(-.63f+shift,r*cosf(a+delta),r*sinf(a+delta));};
   V n={.43f,-sinf(a),cosf(a)};
   V c=shade(f(.64f,.13f,.02f),n,0x8094ac)*.62f+V{25,176,249}*pow;
   auto k=[&](float r,float d,float depth,float b){return Vert{project(f(r,d,depth)),c*b};};
   quad(k(.21f,.1f,0,.32),k(.65f,.13f,.03f,1),k(.67f,.27f,-.05f,.36f),k(.21f,.29f,-.09f,.12f));
   quad(k(.65f,.13f,.03f,1),k(1.24f,.29f,.025f,1.37f),k(1.24f,.44f,-.065f,.21f),k(.67f,.27f,-.05f,.36f));
  }
  band(o,-.18f,.01f,-.32f,.187f,0x596f99);
  band(o,-.32f,.187f,-.61f,.274f,0x283244);
  if(blue>.02f)band(o,.022f,1.4f,.02f,1.344f,-0x7dffff,.51f+pow);
 }
 void fuselage(){
  struct F{float x,r,z,bump;};
  F table[]={{35.4f,.02f,-.75f,0},{35.26f,.64f,-.76f,0},{34.83f,1.26f,-.71f,0},{34,1.85f,-.55f,0},{33,2.25f,-.42f,.17f},{32,2.56f,-.33f,.92f},{31,2.81f,-.23f,1.25f},{29.4f,3.04f,-.11f,1.31f},{27.5f,3.18f,-.05f,1.3f},{24,3.21f,0,1.29f},{21.6f,3.21f,0,1.07f},{19.6f,3.21f,0,.52f},{16.2f,3.21f,0,.04f},{14,3.21f,0,0},{-15.5f,3.21f,0,0},{-19,3.11f,.05f,0},{-22,2.89f,.24f,0},{-25.7f,2.38f,.62f,0},{-30,1.58f,1.03f,0},{-33,.88f,1.28f,0},{-35,.41f,1.62f,0},{-35.34f,.03f,1.65f,0}};
  const int size=sizeof(table)/sizeof(F);
  auto pt=[&](F f,float a){return V{f.x,f.r*cosf(a),f.z+f.r*sinf(a)+f.bump*powf(max(0.f,sinf(a)),3)};};
  auto node=[&](int i,float a,int c){
   V da=pt(table[i],a+.005f)-pt(table[i],a-.005f);
   V dx=pt(table[max(i-1,0)],a)-pt(table[min(i+1,size-1)],a);
   return vertex(pt(table[i],a),da.cross(dx),c);};
  for(int i=0;i<size-1;i++)for(int j=0;j<96;j++){
   float a=j*tau/96,b=(j+1)*tau/96,l=sinf((a+b)*.5);
   int c=l<-.32f?0x273766:l<-.24f?0xff5944:l<-.12f?0xe4e9ef:l<.19f?0x26366c:0xedf2ff;
   quad(node(i,a,c),node(i,b,c),node(i+1,b,c),node(i+1,a,c));
  }
  for(float sign:{-1.f,1.f}){
   for(int i=0;i<80;i++){
    float x=26.4f-.596f*i;
    float y=(3.228f-.03f*powf(max(0.f,abs(x+4)-29.5f),1.25f))*sign;
    if(x<-16)y=(3.24f-.038f*(-16-x))*sign;
    bool door=i%18==1;
    auto w=[&](float u,float v){return V{x+u,y,v};};
    if(door){
     panel(w(.41f,-.95f),w(.41f,.84f),w(-.41f,.84f),w(-.41f,-.95f),0x9aaacf);
     panel(w(.33f,-.86f),w(.33f,.78f),w(-.33f,.78f),w(-.33f,-.86f),0x435078);
    }
    V s={0,sign*.028f,0};
    panel(w(.145f,-.12f)+s,w(.145f,.256f)+s,w(-.145f,.256f)+s,w(-.145f,-.12f)+s,i%9==4?-0x839fc0:-0xffde9d);
   }
   for(float x:{24.f,25.15f,26.3f,27.45f}){
    float y=sign*1.98f;
    panel({x,y,3.06f},{x,y-sign*.29f,3.43f},{x+.47f,y-sign*.29f,3.43f},{x+.47f,y,3.06f},-0xffdc94);
   }
   auto wp=[&](float x,float y,float z){return V{x,y*sign,z};};
   panel(wp(32.76,.05,2.32),wp(32.14,.05,3.11),wp(31.87,1.19,3.06),wp(32.5,1.38,2.3),-0x0b1628);
   panel(wp(32.41,1.5,2.31),wp(31.81,1.28,3.05),wp(30.97,1.78,3.05),wp(31.39,1.98,2.3),-0x10213e);
   panel(wp(31.3,1.98,2.31),wp(30.87,1.84,3.04),wp(29.79,1.98,3.03),wp(29.9,2.17,2.36),-0x172b47);
   panel(wp(-16,.32,2.77),wp(-29.5,.17,14.31),wp(-33.2,.15,14.23),wp(-32.8,.22,1.47),0x314d83);
   panel(wp(-29.51,.18,14.36),wp(-24.4,.28,10.06),wp(-33.08,.19,11.44),wp(-33.2,.17,14.3),0xf53744);
   panel(wp(-24.5,.28,10),wp(-23.3,.28,9.21),wp(-33.01,.22,9.54),wp(-33.1,.22,11.34),0xdde8fa);
  }
  rod({-29.53,0,14.23},{-16,0,2.75},.285,0xb3c3cf);
 }
 void wings(float sign){
  float ys[]={1.8f,5.f,11.05f,15.f,20.8f,26.f,29.8f};
  float chord[]={14.f,12.7f,9.71f,7.2f,5.75f,3.37f,1.85f};
  float a[]={0,.024f,.09f,.19f,.32f,.5f,.69f,.83f,.85f,.95f,1};
  for(int j=0;j<6;j++){
   auto pt=[&](int k,float u,float d){
    float y=ys[k],c=chord[k],x=9.72f-y*.695f;
    return V{x-c*u,y*sign,-1.37f+y*.109f+(.19f-.4f*u)+d*(.023f+.057f*c*sinf(sqrtf(u)*3.11f))};};
   for(int i=0;i<10;i++){
    float u=a[i],v=a[i+1];
    for(float d:{1.f,-1.f}){
     int c=i<2?0xcbd8e8:i==7?0x364058:i>=8?0x8597ae:0xaabbd3;
     panel(pt(j,u,d),pt(j+1,u,d),pt(j+1,v,d),pt(j,v,d),c,V{.14f*(i<2?4.f:1.f),-.1f*sign,d});
     if(i==2||i==6)rod(pt(j,u,d),pt(j+1,u,d),.022f,0x243453,5);
    }
    if(j==5)panel(pt(6,u,1),pt(6,u,-1),pt(6,v,-1),pt(6,v,1),0x435063);
   }
   for(float u:{0.f,1.f})panel(pt(j,u,-1),pt(j,u,1),pt(j+1,u,1),pt(j+1,u,-1),0x6882a5);
  }
  V w={-10.95f,29.83f*sign,2.06f};
  rod(w,w+V{.18,0,0},.17f,sign==1?-0xff3e19:-0x3cffa7);
  V a1={-21.1f,0,1.36f},a2={-32.87f,11.1f*sign,3.f},a3={-35.26f,11.08f*sign,2.97f},a4={-31.63f,0,1.24f};
  panel(a1,a2,a3,a4,0xa9bbda);rod(a1,a2,.19f,0xc0caca);
 }
 void wheels(float x,float y,bool nose){
  float rad=nose?.51f:.64f;
  V center={x,y,-5.82f+rad};
  V q={x,y,-1.6f};
  rod(q,center,.163f,0xb2b5b4);
  rod(q+V{1.4f,0,-.4f},center+V{0,0,.45f},.093f,0x8693ad);
  rod(q+V{0,-.6f,-.1f},center+V{0,0,.75f},.091f,0x9fb0b4);
  for(float side:{-1.f,1.f})for(float off:{-.75f,.75f}){
   if(nose&&off>0)continue;
   V hub=center+V{nose?0.f:off,side*.37f,0};
   V h={0,.21f,0};
   rod(hub-h,hub+h,rad,0x101626,24);
   for(int j=0;j<24;j++){
    float a=tau*j/24+run,b=tau*(j+1)/24+run;
    V p={cosf(a),0,sinf(a)},r={cosf(b),0,sinf(b)};
    for(float k:{1.f,-1.f}){
     V hs=hub+h*k;
     panel(hs+p*rad,hs+r*rad,hs+r*(rad*.54f),hs+p*(rad*.54f),0x151626);
     panel(hs+p*(rad*.54f),hs+r*(rad*.54f),hs+r*(rad*.14f),hs+p*(rad*.14f),j%3?0x828294:0x31304a);
    }
   }
  }
 }
};
extern "C" void drawplane(uint32_t* dst,int w,int h,float* a,float* pins){
 Scene s;s.w=w;s.h=h;s.pixels=dst;memset(dst,0,w*h*4);s.depth.resize(w*h);
 s.eye={a[0],a[1],a[2]};V target={a[3],a[4],a[5]};
 s.fwd=(target-s.eye).unit();
 V R=s.fwd.cross({0,0,1}).unit(),U=R.cross(s.fwd);
 float theta=a[6]*tau/360;
 s.right=R*cosf(theta)+U*sinf(theta);s.up=U*cosf(theta)-R*sinf(theta);
 s.lens=a[7]*w/540;s.cx=a[8]*w/540;s.cy=a[9]*w/540;
 s.sec=a[10];s.blue=a[11];s.gear=a[12];s.run=a[13];
 if(!a[14])s.fuselage();
 int idx=0;
 for(float sign:{1.f,-1.f}){
  if(a[14]&&sign<0)continue;
  s.wings(sign);
  for(int j=1;j>=0;j--){
   s.turbine(sign,j,a[15+(sign>0 ? idx : 5-idx)]);
   V p=Scene::pod(sign,j);
   for(V off:{V{0,0,0},V{0,0,1.42},V{0,1.42,0},V{-5.88,0,0},V{1,0,0}}){
    V proj=s.project(p+off);*pins++=proj.x*540/w;*pins++=proj.y*540/w;
   }
   idx++;
  }
 }
 if(s.gear>.5f){
  s.wheels(25.1f,0,true);
  for(float sign:{1.f,-1.f}){
   s.wheels(-3.9f,5.79f*sign,false);s.wheels(-6.1f,1.88f*sign,false);
  }
 }
 for(V p:{V{35.4f,0,0},V{-35.f,0,1.6f},V{0,0,0},V{-4,5.8f,-5.82f},V{25.1f,0,-5.82f},V{-11,29.8f,2.1f},V{-11,-29.8f,2.1f},V{7,0,3.25f}}){
  V pp=s.project(p);*pins++=pp.x*540/w;*pins++=pp.y*540/w;
 }
}

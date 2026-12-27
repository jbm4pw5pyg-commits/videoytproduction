// Time-varying billows in the air column. Reuse the studio's value-noise lattice.
#include "../nyos/short/mist.cpp"
extern "C" void field(uint32_t* dst,int w,int h,int mode,float t,float amp,float ox,float oy,float zoom){
 float scale=542.f/w;
 for(int j=0;j<h;++j){
  float y=(j*scale-1-oy)/zoom;
  for(int i=0;i<w;++i){
   int id=i+j*w;
   dst[id]=0;
   float x=(i*scale-1-ox)/zoom;
   float a,b,r,g,u,v,n,q,z;
   if(mode==0){
    float high=std::min(550.f,64.f+238.f*t);
    if(y>14 || y<-high-100)continue;
    float height=-y;
    float radius=63+.22f*height+92*smooth((height-310)/145);
    float d=(x+height*.14f)/radius;
    if(fabsf(d)>1.65)continue;
    u=(x-.08f*y)/69; v=(y+132*t)/82;
    z=.63f*t;
    float warp=noise(u*.77f,v*.6f,z*.5f);
    u+=warp*.52f;v+=warp*.54f;
    float n1=noise(u,v,z);
    float n2=noise(2.23f*u,2.4f*v,1.4f*z);
    n=.54f*n1+.31f*n2+.145f*noise(4.37f*u,4.1f*v,z*3)+.08f*noise(u*10,v*10,3*z);
    float delta=std::max(0.f,(height-high+85)/114);
    q=1-d*d-delta*delta+n*.82f;
    a=smooth(3.1f*q)*smooth((height+10)/27)*amp;
    float rim=clamp(.17f+.47f*n+.21f*d+.54f*(1-clamp(q))+.15f*n2);
    float fire=clamp((1.1f-height/211)*(.82f+n*.77f+.26f*n2));
    b=63+106*rim-21*fire;
    g=34+105*rim+100*fire*fire;
    r=40+70*rim+245*fire;
   }else{
    u=(x+145*t)/132;v=(y+32*t)/89;z=.4f*t;
    float k=noise(.53f*u,.62f*v,z);
    float n1=noise(u+k,v+k,z);
    n=.51f*k+.34f*n1+.19f*noise(2.23f*u,2.4f*v,1.4f*z)+.115f*noise(4.37f*u,4.1f*v,z*3)+.06f*noise(u*10,v*10,3*z);
    a=amp*smooth(.54f+n);
    if(mode==2)a*=smooth((y+64)/172);
    if(mode==3)a*=smooth((-y+52)/160);
    float rim=clamp(.44f+.57f*n+.16f*n1);
    b=59+125*rim;g=31+104*rim;r=35+69*rim;
    if(mode==2){r+=17;g+=36;b+=61;}
   }
   auto pix=[](float c){return (uint32_t)std::min(255.f,std::max(0.f,c+.5f));};
   dst[id]=(pix(a*255)<<24)|(pix(a*r)<<16)|(pix(a*g)<<8)|pix(a*b);
  }
 }
}

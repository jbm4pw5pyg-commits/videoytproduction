// Low layer flowing over the illustrated valley floor. March in landscape coordinates.
// Generates premultiplied BGRA, keeping the landscape painting out of the simulation.
#include <cstdint>
#include <cmath>
#include <algorithm>
using std::exp;
using std::sqrt;
namespace {
inline float clamp(float x){return std::max(0.f,std::min(1.f,x));}
inline float smooth(float x){x=clamp(x);return x*x*(3-2*x);}
inline float lerp(float a,float b,float t){return a+t*(b-a);}
constexpr int mask=63;
float lattice[64][64][64];
inline float noise(float x,float y,float z){
    int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);
    float s=smooth(x-i),t=smooth(y-j),u=smooth(z-k);
    int l=(i+1)&mask,m=(j+1)&mask,n=(k+1)&mask;
    i&=mask;j&=mask;k&=mask;
    return lerp(lerp(lerp(lattice[k][j][i],lattice[k][j][l],s),
                     lerp(lattice[k][m][i],lattice[k][m][l],s),t),
                lerp(lerp(lattice[n][j][i],lattice[n][j][l],s),
                     lerp(lattice[n][m][i],lattice[n][m][l],s),t),u);
}
struct Point {float y,x,width,height;};
const Point route[]={
    {300,535,75,15},{435,530,71,35},{480,551,51,43},{535,510,93,55},
    {609,419,152,79},{649,500,164,88},{712,634,186,99},
    {815,467,215,129},{910,485,229,155},{1000,504,261,175},
    {1130,440,320,211},{1510,520,500,242},{1900,450,530,275}
};
Point river(float y){
    const Point *s=route;
    while(y>s[1].y && s<route+11)++s;
    float w=clamp((y-s[0].y)/(s[1].y-s[0].y));
    return {y,lerp(s[0].x,s[1].x,smooth(w)),lerp(s[0].width,s[1].width,w),lerp(s[0].height,s[1].height,w)};
}
}
extern "C" void init_noise(){
    uint32_t v=24239;
    for(auto &layer:lattice)for(auto &row:layer)for(auto &value:row){
        v^=v<<13;v^=v>>17;v^=v<<5;
        value=2*(v/4294967296.f)-1;
    }
}
extern "C" void render_mist(uint8_t* view,int width,int height,float t,float front,float zoom,float ox,float oy){
    #pragma omp parallel for num_threads(2) schedule(dynamic,32)
    for(int j=0;j<height;++j){
        float sy=(j-oy)/zoom;
        if(sy<312 || sy>front+90)continue;
        float sz=std::max(.31f,std::min(1.63f,(sy-248)/650));
        // Composite from the shaded ground up to the moonlit banks.
        for(int slice=0;slice<=21;++slice){
            float alt=(slice+.25f)*9.4f*sz;
            float y=sy+alt*.71f;
            auto p=river(y);
            float h=alt/p.height;
            if(h>1.45f || y>front+75*sz || y<356)continue;
            float lead=std::max(0.f,1+(y-front)/(135.f*sz));
            float fade=smooth((y-356)/122);
            float v=logf(std::max(.3f,(y-184)/690.f))*9.8f - 3.75f*t;
            float z=alt/(78*sz)+.64f*t;
            int from=std::max(0,int(ox+zoom*(p.x-p.width*1.45f)));
            int to=std::min(width,int(ox+zoom*(p.x+p.width*1.45f)));
            for(int i=from;i<to;++i){
                auto dst=&view[(j*width+i)*4];
                float x=(i-ox)/zoom;
                float r=(x-p.x)/p.width;
                float d=r*r+lead*lead+h*h*.9f;
                if(d>2.2f)continue;
                float u=(x-.68f*p.x-160)/(113*sz);
                float big=noise(u,v,z);
                float med=noise(u*2.24f+2,v*2.17f+1,z*2.65f-t);
                float n=big*.69f+med*.47f;
                float q=1-d+n;
                if(q<-.41f)continue;
                float small=noise(u*5.31f,v*5.41f,z*5.11f+t);
                float fine=noise(u*12.01f,v*12.9f,z*11.f+t);
                q+=small*.18f+fine*.09f;
                float a=clamp((q+.09f)*.38f)*fade;
                if(a<.003f)continue;
                float rim=smooth((h-.28f)*1.49f+.28f*med+.16f*small+.10f*fine);
                float illum=clamp(.04f+.60f*rim+.14f*big+.14f*med+.075f*small+.045f*fine+.08f*r);
                float val=clamp(.02f+.98f*illum);
                float b=132+123*val,g=70+184*val,red=52+193*val*val;
                float rest=1-a;
                dst[0]=uint8_t(a*b+rest*dst[0]+.5f);
                dst[1]=uint8_t(a*g+rest*dst[1]+.5f);
                dst[2]=uint8_t(a*red+rest*dst[2]+.5f);
                dst[3]=uint8_t(a*255+rest*dst[3]+.5f);
            }
        }
    }
}

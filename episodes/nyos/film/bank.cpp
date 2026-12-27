// Same seeded noise field as the opening, reprojected into the street.
#include "../short/mist.cpp"
extern "C" void bank(uint8_t* view,int width,int height,float t,float front,float zoom,float ox,float oy){
    #pragma omp parallel for num_threads(2) schedule(dynamic,24)
    for(int j=0;j<height;j++){
        float sy=(j-oy)/zoom;
        if(sy<206 || sy>front+125)continue;
        float sz=std::max(.32f,(sy-150)/440);
        for(int k=0;k<16;k++){
            float alt=(k+.25f)*9.4f*sz;
            float y=sy+alt*.74f;
            if(y<268 || y>front+150)continue;
            float x0=257.f-64*smooth((y-310)/170)-41*smooth((y-500)/80)+87*smooth((y-611)/234);
            float w=24+89*smooth((y-270)/218)+296*smooth((y-461)/290)+130*smooth((y-671)/360);
            float m=std::max(0.f,1+(y-front)/(116*sz));
            float level=alt/(119*sz);
            float f=m*m+level*level;
            float z=alt/(69*sz)+.55f*t;
            float v=logf(std::max(.22f,(y-148)/392))*6.2f - 3.32f*t;
            float fade=smooth((y-268)/88);
            for(int i=0;i<width;i++){
                float x=(i-ox)/zoom;
                float r=(x-x0)/w;
                float d=f+r*r;
                if(d>2.4f)continue;
                float u=(x-.61f*x0-118)/(102*sz);
                float big=noise(u,v,z);
                float med=noise(u*2.24f+2,v*2.17f+1,z*2.65f-t);
                float small=noise(u*5.31f,v*5.41f,z*5.11f+t);
                float fine=noise(u*13.f,v*12.9f,z*11.f+t);
                float q=1-d+big*.66f+med*.39f+small*.203f+fine*.099f;
                float a=clamp((q+.14f)*.41f)*fade;
                if(a<.003f)continue;
                auto dst=&view[(j*width+i)*4];
                float rim=smooth((level-.28f)*1.59f+.28f*med+.16f*small+.10f*fine);
                float val=clamp(.05f+.61f*rim+.14f*big+.14f*med+.075f*small+.045f*fine+.08f*r);
                float b=112+143*val,g=64+177*val,red=51+172*val*val;
                float rest=1-a;
                dst[0]=uint8_t(a*b+rest*dst[0]+.5f);
                dst[1]=uint8_t(a*g+rest*dst[1]+.5f);
                dst[2]=uint8_t(a*red+rest*dst[2]+.5f);
                dst[3]=uint8_t(a*255+rest*dst[3]+.5f);
            }
        }
    }
}

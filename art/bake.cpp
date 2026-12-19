// Marisol offline irradiance baker. Embree 4 C entry points, Z up.
#include <cmath>
#include <cstdio>
#include <algorithm>
#include <vector>
#include <cstdint>
struct Vec{
 float x,y,z;
 Vec operator+(Vec b)const{return{x+b.x,y+b.y,z+b.z};}
 Vec operator-(Vec b)const{return{x-b.x,y-b.y,z-b.z};}
 Vec operator*(float f)const{return{x*f,y*f,z*f};}
 float dot(Vec b)const{return x*b.x+y*b.y+z*b.z;}
 float len()const{return sqrtf(dot(*this));}
 Vec unit()const{return *this*(1/std::max(.000001f,len()));}
 Vec cross(Vec b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
struct alignas(16) RayHit{Vec O;float tnear;Vec D;float time;float tfar;unsigned mask,id,flags;Vec Ng;float u,v;unsigned prim,geom,inst[50];};
using H=void*;
extern "C"{
H rtcNewDevice(const char*);H rtcNewScene(H);H rtcNewGeometry(H,int);
void rtcSetSharedGeometryBuffer(H,int,unsigned,int,const void*,size_t,size_t,size_t);
void rtcCommitGeometry(H);unsigned rtcAttachGeometry(H,H);void rtcCommitScene(H);
void rtcIntersect1(H,RayHit*,void*);void rtcOccluded1(H,RayHit*,void*);
}
struct Vertex{Vec p,n;float u,v,t;};
struct Tri{unsigned a,b,c;};
struct Light{Vec p;float power;};
std::vector<Light> lights;
H scene;
float trace(Vec p,Vec d,float far=80.f){
 RayHit r;r.O=p;r.tnear=.003f;r.D=d;r.time=0;r.tfar=far;r.mask=~0u;r.id=0;r.flags=0;r.geom=~0u;
 if(far<79)rtcOccluded1(scene,&r,nullptr);else rtcIntersect1(scene,&r,nullptr);return r.tfar;
}
// Visibility links are temporary. Store first hits and barycentrics, then reuse
// the cosine-weighted transport operator for diffuse interreflection.
struct Finish{Vec color;float leaf,opaque;};
struct Link{unsigned face;unsigned short u,v;};
struct Path{unsigned first,count;float occlusion;};
std::vector<Vertex> vs;
std::vector<Finish> surface;
std::vector<Tri> fs;
std::vector<Vec> primary,field,outgoing;
std::vector<Path> paths;
std::vector<Link> links;
float sat(float x){return std::clamp(x,0.f,1.f);}
Vec product(Vec a,Vec b){return {a.x*b.x,a.y*b.y,a.z*b.z};}
float fract(float x){return x-floorf(x);}
constexpr float pi=3.14159265359;
constexpr unsigned horizon=0xFFFFFFFF;
Vec sampleHit(Link l){
 Tri t=fs[l.face];
 float u=l.u/65535.f,v=l.v/65535.f;
 return outgoing[t.a]*(1.f-u-v)+outgoing[t.b]*u+outgoing[t.c]*v;
}
Vec sky(Vec d){
 const float cosAngle=sat(d.dot({-.344f,.832f,.435f}));
 float spot=cosAngle*cosAngle;spot=spot*spot;spot=spot*spot;spot=spot*spot;
 // A brighter break in the clouds over the water, a darker inland hemisphere.
 float x=(.67f+1.33f*sat(d.z)+.37f*sat(d.y))*(1-.78f*sat(-2.5f*d.z));
 return Vec{.95f,1.18f,1.31f}*(x*1.32f)+Vec{1.21f,1.28f,1.33f}*(2.64f*spot);
}
Vec lamp(Vec p,Vec n,float oc,bool leaf){
 Vec sum={0,0,0};
 for(auto l:lights){
  Vec delta=l.p-p;float d=delta.len();
  if(d>7.75f||l.power<.0001f)continue;
  int count=d>3.7?3:8;float radius=l.power>1?.51f:.131f;
  float gain=0;
  for(int i=0;i<count;i++){
   float a=i*2.39996f,r=radius*sqrtf((i+.5f)/count);
   Vec L=delta+Vec{cosf(a)*r,sinf(a)*r,r*.75f*sinf(1.4f+a*3)};
   float dist=L.len();Vec dir=L.unit();
   float nd=std::max(0.f,n.dot(dir));
   if(leaf)nd=nd*.7f+.19f;
   if(nd<.001f)continue;
   if(dist<.16f||trace(p,dir,std::max(.01f,dist-.132f))>0)
     gain+=nd/(dist*dist+.105f+radius*radius*.83f);
  }
  sum=sum+Vec{1.f,.471f,.173f}*(gain/count*sat((7.75f-d)*.6f)*l.power*.74f*(.84f+.16f*oc));
 }
 return sum;
}
Vec gather(Vec p,Vec n,unsigned rays,bool leaf,Link* save,float& occ){
 n=n.unit();
 Vec t=(fabs(n.z)<.84f?Vec{0,0,1}:Vec{1,0,0}).cross(n).unit();
 Vec b=n.cross(t);
 p=p+n*.0031f;
 float rot=fract(p.dot({.01926f,.06131f,.0424f}))*6.283185f;
 if(!save){unsigned h=unsigned((p.x+11)*997) * 48611u ^ unsigned((p.y+10)*953) * 18181u;rot=fract(sinf(h*.0003f)*4487.335f)*2*pi;}
 float oc=0,shortOc=0;Vec sum={};
 int back=leaf?rays/4:0;
 for(unsigned i=0;i<rays;i++){
  float a=(i+1)*2.39996323f+rot;
  float r2=i<back?((i+.5f)/back):((i-back+.5f)/(rays-back));
  Vec d=(t*cosf(a)+b*sinf(a))*sqrtf(r2)+n*(sqrtf(1-r2)*(i<back?-1.f:1.f));
  RayHit q;
  q.O=p;q.tnear=leaf?.024f:.0026f;q.D=d;q.time=0;q.tfar=64;q.mask=~0u;q.id=q.flags=0;q.geom=~0u;
  rtcIntersect1(scene,&q,nullptr);
  oc+=q.tfar/(q.tfar+.39f);shortOc+=q.tfar/(q.tfar+.071f);
  Link l={horizon,0,0};
  if(q.geom==~0u)sum=sum+sky(d);
  else{
   l={q.prim,(unsigned short)(sat(q.u)*65535),(unsigned short)(sat(q.v)*65535)};
   if(!save)sum=sum+sampleHit(l);
  }
  if(save)save[i]=l;
 }
 oc/=rays;shortOc/=rays;
 occ=sat(.37f*oc+.63f*shortOc);
 Vec fill=Vec{.057f,.067f,.072f}*(.05f+occ*.95f);
 return (sum*(1.f/rays)+lamp(p,n,occ,leaf)+fill)*(.38f+.62f*shortOc);
}
int main(){
 FILE* f=fopen("scene.raw","rb");FILE* props=fopen("surfaces.raw","rb");
 unsigned v,t,opaque,linkCount=0;
 while(fread(&v,4,1,f)){
  if(fread(&t,4,1,f)!=1||fread(&opaque,4,1,f)!=1)return 2;
  Finish mat;if(fread(&mat,sizeof(mat),1,props)!=1)return 2;
  unsigned base=vs.size();vs.resize(base+v);if(fread(&vs[base],sizeof(Vertex),v,f)!=v)return 2;
  for(unsigned i=base;i<vs.size();i++){
   Finish s=mat;
   if(vs[i].p.z<0&&vs[i].n.z>.9f)s.color={.165,.154,.14};
   surface.push_back(s);
   unsigned samples=mat.leaf?40:mat.opaque?120:32;
   paths.push_back({linkCount,samples,0});linkCount+=samples;
  }
  for(int i=0;i<t;i++){
   Tri a;if(fread(&a,12,1,f)!=1)return 2;
   if(mat.opaque)fs.push_back({a.a+base,a.b+base,a.c+base});
  }
 }
 fclose(f);fclose(props);
 f=fopen("lights.raw","rb");Light L;while(fread(&L,sizeof(L),1,f))lights.push_back(L);fclose(f);
 H dev=rtcNewDevice("threads=7");scene=rtcNewScene(dev);H g=rtcNewGeometry(dev,0);
 rtcSetSharedGeometryBuffer(g,1,0,0x9003,vs.data(),0,sizeof(Vertex),vs.size());
 rtcSetSharedGeometryBuffer(g,0,0,0x5003,fs.data(),0,sizeof(Tri),fs.size());
 rtcCommitGeometry(g);rtcAttachGeometry(scene,g);rtcCommitScene(scene);
 printf("%ld vertices, %ld triangles, %ld lamps, %u cached visibility rays\n",vs.size(),fs.size(),lights.size(),linkCount);fflush(stdout);
 links.resize(linkCount);primary.resize(vs.size());outgoing.resize(vs.size());
 #pragma omp parallel for schedule(dynamic,256)
 for(int i=0;i<(int)vs.size();i++){
  Path& a=paths[i];auto v=vs[i];
  primary[i]=gather(v.p,v.n,a.count,surface[i].leaf,&links[a.first],a.occlusion);
 }
 field=primary;puts("Sky and area lights solved.");fflush(stdout);
 for(int pass=0;pass<4;pass++){
  #pragma omp parallel for
  for(int i=0;i<(int)vs.size();i++)outgoing[i]=product(field[i],surface[i].color)*std::clamp(vs[i].t,.32f,1.4f);
  if(pass==3)break;
  #pragma omp parallel for schedule(dynamic,128)
  for(int i=0;i<(int)vs.size();i++){
   auto a=paths[i];Vec s={};
   for(unsigned j=0;j<a.count;j++){auto l=links[a.first+j];if(l.face!=horizon)s=s+sampleHit(l);}
   field[i]=primary[i]+s*((.48f+.52f*a.occlusion)/a.count);
  }
  printf("Diffuse transport pass %d\n",pass+1);fflush(stdout);
 }
 f=fopen("lighting.raw","wb");fwrite(field.data(),12,vs.size(),f);fclose(f);
 f=fopen("direct.raw","wb");fwrite(primary.data(),12,vs.size(),f);fclose(f);
 int w=972,h=1080;field.resize(w*h);
 #pragma omp parallel for schedule(dynamic,128)
 for(int i=0;i<w*h;i++){float oc;field[i]=gather({(i%w+.5f)/54-9,(i/w+.5f)/54-8,.0002f},{0,0,1},96,false,nullptr,oc);}
 f=fopen("paving.raw","wb");fwrite(field.data(),12,w*h,f);fclose(f);
}

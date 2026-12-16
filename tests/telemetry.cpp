// VST 2.4 ABI test of actual read-only meter parameters, binding and adaptation.
#include "mpc_vst2_abi.h"
#include <dlfcn.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <array>
#include <random>
#include <cstring>
static VstIntPtr host(AEffect*,VstInt32 op,VstInt32,VstIntPtr,void*,float){return op==audioMasterVersion?2400:0;}
static void check(bool x,const char* s){if(!x){fprintf(stderr,"FAIL: %s\n",s);exit(1);}}
static constexpr double pi=3.14159265358979323846;
int main(int argc,char** argv){
 check(argc==2,"plugin path");void* lib=dlopen(argv[1],RTLD_NOW);check(lib,"load");auto entry=reinterpret_cast<AEffect*(*)(audioMasterCallback)>(dlsym(lib,"VSTPluginMain"));check(entry,"entry");
 auto* e=entry(host);check(e&&e->numParams==59&&e->numInputs==2&&e->numOutputs==2,"ABI count/channel layout");check(e->initialDelay==384,"reported latency");
 auto d=[&](int op,int i=0,VstIntPtr value=0,void* p=nullptr,float f=0){return e->dispatcher(e,op,i,value,p,f);};
 d(effOpen);d(effSetSampleRate,0,0,nullptr,48000);d(effSetBlockSize,0,128);d(effMainsChanged,0,1);
 for(int j=31;j<59;++j)check(!d(effCanBeAutomated,j),"telemetry not automation");
 auto val=[&](int i,float lo,float hi){return lo+e->getParameter(e,i)*(hi-lo);};
 std::array<float,128> a{},b{},l{},r{};float* in[]={a.data(),b.data()},*out[]={l.data(),r.data()};
 float spL=0,spR=0;int n=0;
 for(int block=0;block<1500;++block){for(int i=0;i<128;++i,++n){a[i]=.5f*sin(2*pi*1000*n/48000);b[i]=.25f*sin(2*pi*1000*n/48000);}
 e->processReplacing(e,in,out,128);
 if(block>=1480)for(int i=0;i<128;++i){spL=std::max(spL,fabsf(l[i]));spR=std::max(spR,fabsf(r[i]));}}
 float ml=val(31,-60,6),mr=val(32,-60,6),ol=val(33,-60,0),orr=val(34,-60,0);
 check(fabs(ml+6.0206)<.15&&fabs(mr+12.0412)<.15,"input calibrated relative dBFS");
 check(fabs(ol-20*log10(spL))<.15&&fabs(orr-20*log10(spR))<.15,"output peak vs independent observed sample");
 fprintf(stderr,"PASS: 28 read-only telemetry parameters, 384-sample latency, input L %.3f/R %.3f dBFS, output L %.3f/R %.3f vs measured %.3f/%.3f dBFS\n",ml,mr,ol,orr,20*log10(spL),20*log10(spR));
 // select factory Trap Master, +6dB input ensures real gain reduction while processing
 d(effSetProgram,0,1);e->setParameter(e,0,18.f/30.f);
 std::mt19937 rng(5362);std::uniform_real_distribution<float> noise(-1,1);n=0;
 for(int block=0;block<3750;++block){for(int i=0;i<128;++i,++n){double t=double(n)/48000,beat=fmod(t,.5);float bass=.72f*exp(-beat*9)*sin(2*pi*(46*t+5*(1-exp(-beat*25))));float chord=.14f*(sin(2*pi*261.626*t)+sin(2*pi*311.127*t)+sin(2*pi*391.995*t));float h=.07f*exp(-fmod(t,.125)*50)*noise(rng);a[i]=bass+chord+h;b[i]=bass+chord-h;}e->processReplacing(e,in,out,128);}
 check(e->getParameter(e,3)>.5&&val(56,0,100)>40,"automatic mode and live confidence");
 check(val(52,0,24)>0.05||val(37,0,24)>.05,"actual gain reduction");
 fprintf(stderr,"PASS: automatic programme adaptation; final GR %.2f dB, K loudness %.2f LU, confidence %.2f%%\n",val(52,0,24),val(53,-60,0),val(56,0,100));
 // Fixture for SDK skin preview. Values are measured at the end of actual
 // playback; the rendered image is a software preview, not an MPC photograph.
 const char* names[]={"Input L","Input R","Output L","Output R","Recon Peak L","Recon Peak R","Sub GR","Low GR","Mid GR","Presence GR","Air GR","Sub RMS","Low RMS","Mid RMS","Presence RMS","Air RMS","Sub Auto","Low Auto","Mid Auto","Presence Auto","Air Auto","Final GR","K Loudness","K Short","Auto Drive","Confidence","Input Crest","Correlation"};
 const float lo[]={-60,-60,-60,-60,-60,-60,0,0,0,0,0,-60,-60,-60,-60,-60,-2.5,-2.5,-2.5,-2.5,-2.5,0,-60,-60,-6,0,0,-1};
 const float hi[]={6,6,0,0,3,3,24,24,24,24,24,0,0,0,0,0,1.5,1.5,1.5,1.5,1.5,24,0,0,12,100,40,1};
 puts("Auto Master=On");puts("Style=Trap");puts("Target=-10");puts("Amount=80");puts("Input Gain=6");puts("Ceiling=-1.2");puts("Punch Guard=85");
 for(int j=0;j<28;++j)printf("%s=%.5f\n",names[j],val(31+j,lo[j],hi[j]));
 d(effMainsChanged,0,0);d(effClose);dlclose(lib);
}

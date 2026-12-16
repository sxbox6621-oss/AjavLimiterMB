#include "../plugins/AjavLimiterMB/src/MasterDSP.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <random>
#include <chrono>
#include <fstream>
using namespace ajav;
void must(bool c,const char* what){if(!c){std::fprintf(stderr,"FAIL: %s\n",what);std::exit(1);}}
void pass(const char* s){std::printf("PASS: %s\n",s);}
// Independent 8x, 64-tap Blackman sinc reconstruction. No DSP code shared
// with the 4x detector except mathematical definitions.
struct RefPeak{
 static constexpr int N=64,Q=8;double h[Q][N]{};float mem[2][N]{};int w=0;
 RefPeak(){for(int j=0;j<Q;++j){double sum=0;for(int k=0;k<N;++k){double t=k-(N/2-1)-double(j)/Q;double win=.42-.5*cos(2*Pi*k/(N-1))+.08*cos(4*Pi*k/(N-1));h[j][k]=win*(fabs(t)<1e-12?1:sin(Pi*t)/(Pi*t));sum+=h[j][k];}for(double& a:h[j])a/=sum;}}
 float tick(float l,float r){mem[0][w]=l;mem[1][w]=r;double p=std::max(fabs(l),fabs(r));
 for(int q=0;q<Q;++q){double a=0,b=0;for(int k=0;k<N;++k){int t=(w-k+N)%N;a+=mem[0][t]*h[q][k];b+=mem[1][t]*h[q][k];}p=std::max({p,fabs(a),fabs(b)});}w=(w+1)%N;return float(p);}
};
void wave(const char* path,const std::vector<float>& v,int rate){
 std::ofstream f(path,std::ios::binary);auto w=[&](unsigned x,int n){for(int i=0;i<n;++i)f.put(char((x>>(8*i))&255));};
 f.write("RIFF",4);w(36+v.size()*2,4);f.write("WAVEfmt ",8);w(16,4);w(1,2);w(2,2);w(rate,4);w(rate*4,4);w(4,2);w(16,2);f.write("data",4);w(v.size()*2,4);
 for(float x:v)w(static_cast<unsigned>(static_cast<int>(std::lround(clamp(x,-1,1)*32767))),2);
}
int main(int argc,char** argv){
 // Published BS.1770 48k coefficients: verify against standard numerical values.
 auto sh=kShelf(48000),hp=kHigh(48000);
 must(std::abs(sh.b0-1.53512485958697)<1e-12&&std::abs(sh.b1+2.69169618940638)<1e-12&&std::abs(sh.b2-1.19839281085285)<1e-12&&std::abs(sh.a1+1.69065929318241)<1e-12&&std::abs(sh.a2-.73248077421585)<1e-12,"BS.1770 shelf coefficients");
 must(std::abs(hp.a1+1.99004745483398)<1e-12&&std::abs(hp.a2-.99007225036621)<1e-12,"BS.1770 RLB coefficients");
 pass("48 kHz K weighting agrees with published coefficients to 1e-12");
 for(int rate:{44100,48000,96000}){
  double worst=0;
  for(double hz:{25.,60.,120.,180.,500.,1000.,2000.,4500.,6500.,10000.,18000.}){
   Bank bank;XCoef c[4];float f[]={120,500,2000,6500};for(int j=0;j<4;++j)c[j]=lr(f[j],rate);
   double in=0,out=0;int n=rate;for(int i=0;i<n;++i){float L=.5f*std::sin(2*Pi*hz*i/rate);float bb[2][5];bank.tick(L,L,c,bb);float s=0;for(int j=0;j<5;++j)s+=bb[0][j];if(i>n/2){in+=double(L)*L;out+=double(s)*s;}}
   worst=std::max(worst,std::abs(10*log10(out/in)));
  }
  std::printf("Crossover %d Hz: worst summed magnitude error %.7f dB (11 tones)\n",rate,worst);must(worst<.001,"phase-compensated crossover reconstruction");
 }
 // Check crossover equality at equal-order corner, with LR4 0.5 amplitude.
 {XCoef c=lr(500,48000);Split s;double l2=0,h2=0;for(int i=0;i<48000;++i){float x=std::sin(2*Pi*500*i/48000),l,h;s.tick(x,c,l,h);if(i>=24000){l2+=double(l)*l;h2+=double(h)*h;}}float ldb=10*log10(l2/12000),hdb=10*log10(h2/12000);std::printf("LR4 at 500 Hz: low %.6f dB high %.6f dB\n",ldb,hdb);must(fabs(ldb+6.0206)<.001&&fabs(hdb+6.0206)<.001,"LR4 -6dB crossover");}
 // Independent K loudness reference: stereo sine at 1 kHz, peak -20 dBFS.
 {Loud l;l.prepare(48000);for(int i=0;i<480000;++i){float a=.1f*sin(2*Pi*1000*i/48000);l.tick(a,a);}std::printf("K-weighted 1 kHz stereo -20 dBFS sine: fast %.3f LU, slow %.3f LU\n",l.inst(),l.shortTerm());must(fabs(l.inst()+20)<.15&&fabs(l.shortTerm()+20)<.35,"calibrated K loudness");}
 {Limit q;float a,z;int first=-1;for(int i=0;i<400;++i){q.tick(i==0?.2f:0,0,i==0?.2f:0,0,1,.1f,1,1,a,z);if(a!=0&&first<0)first=i;}must(first==Look,"lookahead delay");}
 {Master m;m.prepare(48000);Params p;p.bypass=true;m.update(p);for(int i=0;i<48000;++i){float a,z;m.tick(0,0,a,z);}int first=-1;for(int i=0;i<Latency+10;++i){float a,z;m.tick(i==0?.5f:0,0,a,z);if(fabs(a)>1e-6&&first<0)first=i;if(i==Latency)must(fabs(a-.5f)<1e-4,"unity delayed bypass");}must(first==Latency,"384 sample bypass latency");}
 pass("lookahead and latency-aligned unity bypass");
 std::mt19937 rng(5362);std::uniform_real_distribution<float> noise(-1,1);
 for(int rate:{44100,48000,96000}){
 for(int scenario=0;scenario<4;++scenario){
  Master m;m.prepare(rate);Params p;p.input=12;p.ceiling=-1;p.release=65;if(scenario==3)p.threshold[0]=-15; m.update(p);
  RefPeak ref;float pk=0,tp=0;int n=rate*2;for(int i=0;i<n;++i){double t=double(i)/rate;float a=0,b=0;
   if(scenario==0){a=.95f*sin(2*Pi*997*t);b=.7f*sin(2*Pi*541*t);}
   else if(scenario==1){a=.94*sin(2*Pi*.23*i+.8);b=-a;}
   else if(scenario==2){a=.85*noise(rng);b=.85*noise(rng);}
   else {a=.8f*sin(2*Pi*53*t)+.35f*sin(2*Pi*6200*t);b=.7f*sin(2*Pi*60*t)+.2f*sin(2*Pi*4000*t);}
   float l,r;m.tick(a,b,l,r);must(std::isfinite(l)&&std::isfinite(r),"finite output");pk=std::max({pk,fabsf(l),fabsf(r)});tp=std::max(tp,ref.tick(l,r));
  }
  auto met=m.snapshot();std::printf("Limit %dHz test %d: sample %.3f dBFS, reference 8x %.3f dB, final GR %.2f dB\n",rate,scenario,db(pk),db(tp),met.finalGR);
  must(db(pk)<=p.ceiling+.0001,"hard sample ceiling");must(db(tp)<=p.ceiling+.1,"independent 8x reconstructed ceiling (test stimulus)");
 }}
 // Silent auto must not chase noise; six-second music-like original synthetic programme.
 Master m;m.prepare(48000);Params p;p.automatic=true;p.amount=100;p.target=-12;p.profile=1;m.update(p);
 for(int i=0;i<48000*3;++i){float l,r;m.tick(0,0,l,r);must(l==0&&r==0,"silent output");}
 must(std::abs(m.snapshot().drive)<.001&&m.snapshot().confidence==0,"silence does not chase gain");
 Master un;m.prepare(48000);un.prepare(48000);p.automatic=false;un.update(p);p.automatic=true;m.update(p);
 std::vector<float> raw,dry,wet;dry.reserve(48000*16);wet.reserve(48000*16);
 for(int i=0;i<48000*8;++i){double t=double(i)/48000,beat=fmod(t,.5);float kick=.48f*exp(-beat*11)*sin(2*Pi*(46*t+6*(1-exp(-beat*25))));float keys=.05f*(sin(2*Pi*261.626*t)+sin(2*Pi*311.127*t)+sin(2*Pi*391.995*t));float hat=.07f*exp(-fmod(t,.125)*55)*noise(rng);float a=kick+keys+hat,b=kick+keys-hat;raw.push_back(a);raw.push_back(b);float l,r,x,y;un.tick(a,b,x,y);m.tick(a,b,l,r);dry.push_back(x);dry.push_back(y);wet.push_back(l);wet.push_back(r);}
 auto before=un.snapshot(),after=m.snapshot();std::printf("AUTO music: manual K short %.2f LU, auto %.2f LU; drive %.2f dB; confidence %.2f%%; band corrections",before.shortLoud,after.shortLoud,after.drive,after.confidence);for(float v:after.fix){printf(" %+.3f",v);must(v>=-2.5001&&v<=1.5001,"bounded corrections");}puts("");
 must(after.confidence>70&&std::abs(after.drive)>.2,"auto analyses actual programme");
 must(fabs(after.shortLoud-p.target)<fabs(before.shortLoud-p.target),"auto moves programme toward loudness target");
 if(argc>1){std::string root=argv[1];wave((root+"/original-input.wav").c_str(),raw,48000);wave((root+"/manual-master.wav").c_str(),dry,48000);wave((root+"/auto-master.wav").c_str(),wet,48000);}
 auto start=std::chrono::steady_clock::now();for(int i=0;i<48000*4;++i){float l,r;float s=.8f*sin(2*Pi*i/48000*103);m.tick(s,s,l,r);}double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();std::printf("Desktop render speed %.3f seconds per second (not hardware benchmark)\n",sec/4);
 pass("all numerical DSP audits");return 0;
}

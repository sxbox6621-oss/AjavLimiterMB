// Supplemental deterministic tests of implementation invariants and audible controls.
#include "../plugins/AjavLimiterMB/src/MasterDSP.h"
#include <cstdio>
#include <cstdlib>
#include <random>
using namespace ajav;
static void check(bool ok,const char* label){if(!ok){fprintf(stderr,"FAIL: %s\n",label);exit(1);}printf("PASS: %s\n",label);}
int main(){
 std::mt19937 rng(811);std::uniform_real_distribution<float> u(0,2);
 PeakWindow q;float history[Look+1]{};bool exact=true;for(int i=0;i<100000;++i){float x=u(rng);history[i%(Look+1)]=x;float expected=0;for(float v:history)expected=std::max(expected,v);exact &= q.tick(x,Look)==expected;}
 check(exact,"100,000 random running-maximum values match brute-force 193-sample reference exactly");
 for(int rate:{44100,48000,96000}){
 float tau=.1f,c=coeff(tau,rate);double state=0;for(int i=0;i<int(tau*rate);++i)state+=(1-state)*c;
 check(std::abs(state-(1-std::exp(-1.)))<2e-4,"100 ms one-pole time constant reaches 1-e^-1 at sample rate");
 }
 Limit l;float a=0,b=0,delta=0;for(int i=0;i<12000;++i){l.tick(.92f,.46f,.92f,.46f,.5f,coeff(.1f,48000),coeff(.00045f,48000),1,a,b);if(i>Look)delta=std::max(delta,std::abs(a-2*b));}
 check(std::abs(a-.5f)<1e-6&&std::abs(b-.25f)<1e-6&&delta<1e-6,"fully linked limiter preserves 2:1 stereo ratio and applies exact cap");
 check(std::abs(l.gr-(1-.5f/.92f))<1e-5,"reported GR equals actual applied linear gain");
 for(int sign:{-1,1}){
 Master m;m.prepare(48000);Params p;m.update(p);for(int i=0;i<48000*5;++i){float x=.2f*sin(2*Pi*900*i/48000),a,b;m.tick(x,sign*x,a,b);}
 check(std::abs(m.snapshot().correlation-sign)<.0001,"correlation accurately reports identical or opposite polarity channels");
 }
 // Auto amount zero mathematically bypasses all adaptive corrections.
 Master x,y;x.prepare(48000);y.prepare(48000);Params p;p.automatic=false;p.amount=0;x.update(p);p.automatic=true;y.update(p);
 float maxdiff=0;for(int i=0;i<48000*5;++i){float s=.25f*sin(2*Pi*57*i/48000)+.12f*sin(2*Pi*2300*i/48000),a,b,c,d;x.tick(s,s,a,b);y.tick(s,s,c,d);maxdiff=std::max({maxdiff,std::abs(a-c),std::abs(b-d)});}
 check(maxdiff==0,"Auto Master at Amount 0 gives bit-identical manual output");
 Master ref,trimmed;ref.prepare(48000);trimmed.prepare(48000);p=Params{};p.solo=1;ref.update(p);p.trim[0]=-6;trimmed.update(p);double e1=0,e2=0;
 for(int i=0;i<48000*2;++i){float s=.05f*sin(2*Pi*50*i/48000),a,b,c,d;ref.tick(s,s,a,b);trimmed.tick(s,s,c,d);if(i>=48000){e1+=a*a;e2+=c*c;}}
 printf("Sub solo trim response: %.6f dB\n",10*log10(e2/e1));check(fabs(10*log10(e2/e1)+6)<.001,"actual -6 dB trim matches calibrated isolated band level");
 // Rapid movement to range endpoints: all output must remain finite and sample-bounded.
 Master m;m.prepare(48000);p=Params{};p.input=18;p.ceiling=-.1f;m.update(p);float maxpk=0;
 float low[]={60,300,1200,4500},high[]={200,800,3500,10000};
 for(int i=0;i<96000;++i){if(i%128==0){for(int j=0;j<4;++j)p.cross[j]=(i/128%2?low:high)[j];for(int j=0;j<5;++j)p.threshold[j]=(i/128%2?-24:0);m.update(p);}
 float a,b; m.tick(u(rng)-1,u(rng)-1,a,b);if(!std::isfinite(a)||!std::isfinite(b)){fprintf(stderr,"FAIL: not finite\n");return 1;}maxpk=std::max({maxpk,fabsf(a),fabsf(b)});}
 check(db(maxpk)<=p.ceiling+.001,"extreme dynamic crossover/threshold sweeps are finite and sample-ceiling bounded");
 puts("PASS: all supplemental invariants");
}

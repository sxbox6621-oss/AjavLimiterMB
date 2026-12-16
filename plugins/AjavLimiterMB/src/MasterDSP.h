#pragma once
// Original Ajav DSP. No Akai DSP utilities. Double-precision IIR coefficient design,
// complementary LR4 crossover tree, linkable two-stage lookahead dynamics,
// BS.1770 K-weighting and bounded programme-adaptive spectral/loudness control.
#include <array>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <limits>
namespace ajav {
constexpr int Bands=5, Cross=4, Look=192, Latency=Look*2, Grid=512, Taps=48, Phases=4;
constexpr double Pi=3.14159265358979323846;
inline float clamp(float x,float a,float b){return std::max(a,std::min(b,x));}
inline float db(float x){return 20.f*std::log10(std::max(x,1e-10f));}
inline float powerDb(double x){return float(10.*std::log10(std::max(x,1e-20)));}
inline float lin(float d){return std::pow(10.f,d*.05f);}
inline float coeff(float sec,float sr){return 1.f-std::exp(-1.f/std::max(1.f,sec*sr));}
inline float finite(float x){return std::isfinite(x)?clamp(x,-32,32):0.f;}
struct Coef {double b0=1,b1=0,b2=0,a1=0,a2=0;};
struct Biquad {double z1=0,z2=0;float tick(float x,const Coef& c){
 double y=c.b0*x+z1;z1=c.b1*x-c.a1*y+z2;z2=c.b2*x-c.a2*y;return float(y);
 } void reset(){z1=z2=0;}};
struct XCoef{Coef lo,hi,ap;};
inline XCoef lr(float f,float sr){
 double k=std::tan(Pi*clamp(f,10,sr*.45f)/sr),k2=k*k,n=1/(1+std::sqrt(2.)*k+k2);
 double a1=2*(k2-1)*n,a2=(1-std::sqrt(2.)*k+k2)*n;
 return {{k2*n,2*k2*n,k2*n,a1,a2},{n,-2*n,n,a1,a2},{a2,a1,1,a1,a2}};
}
// LR4 LP + HP = the second-order denominator's reversed numerator allpass.
// Cascade the missing later allpasses on every extracted band to equalise phase.
struct Split {Biquad l1,l2,h1,h2;void tick(float x,const XCoef& c,float& l,float& h){
 l=l2.tick(l1.tick(x,c.lo),c.lo);h=h2.tick(h1.tick(x,c.hi),c.hi);
}};
struct Bank {
 Split split[2][Cross]; Biquad phase[2][Bands][Cross];
 void tick(float l,float r,const XCoef* x,float out[2][Bands]){
  const float in[2]={l,r};for(int ch=0;ch<2;++ch){float rest=in[ch];for(int b=0;b<Cross;++b){
    float a,h;split[ch][b].tick(rest,x[b],a,h);rest=h;
    for(int j=b+1;j<Cross;++j)a=phase[ch][b][j].tick(a,x[j].ap);out[ch][b]=a;
  }out[ch][Bands-1]=rest;}
 }
};
// Generalized digital K shelf and RLB filter coefficients from ITU-R BS.1770
// analog prototype parameters (the published 48k coefficient values are tested).
inline Coef kShelf(double sr){
 const double f=1681.974450955533,g=3.999843853973347,q=.7071752369554196;
 double K=std::tan(Pi*f/sr),Vh=std::pow(10.,g/20),Vb=std::pow(Vh,.4996667741545416),a0=1+K/q+K*K;
 return {(Vh+Vb*K/q+K*K)/a0,2*(K*K-Vh)/a0,(Vh-Vb*K/q+K*K)/a0,2*(K*K-1)/a0,(1-K/q+K*K)/a0};
}
inline Coef kHigh(double sr){
 const double f=38.13547087602444,q=.5003270373238773; double K=std::tan(Pi*f/sr),a0=1+K/q+K*K;
 return {1,-2,1,2*(K*K-1)/a0,(1-K/q+K*K)/a0};
}
struct Loud {Coef s,h;Biquad b[2][2];double fast=0,slow=0;double at=0,as=0;
 void prepare(float sr){s=kShelf(sr);h=kHigh(sr);at=coeff(.4f,sr);as=coeff(3.f,sr);}
 void tick(float l,float r){float y=b[0][1].tick(b[0][0].tick(l,s),h),z=b[1][1].tick(b[1][0].tick(r,s),h);
 double e=double(y)*y+double(z)*z;fast+=at*(e-fast);slow+=as*(e-slow);}
 float inst()const{return -.691f+powerDb(fast);}float shortTerm()const{return -.691f+powerDb(slow);}
};
// Oversampled reconstruction peak estimator: phase-normalised Blackman windowed
// sinc fractional delays. Causal group delay 23 samples. Phase 0 includes an
// original sample; 1..3 estimate inter-sample values. Final detector lookahead
// is MUCH longer than reconstruction latency. This is not a certification claim.
struct Recon {
 float kernel[Phases][Taps]{},hist[2][Taps]{};int w=0;
 void prepare(){
  for(int p=0;p<Phases;++p){double sum=0;for(int n=0;n<Taps;++n){
    double t=double(n)-(Taps/2-1)-double(p)/Phases;
    double win=.42-.5*std::cos(2*Pi*n/(Taps-1))+.08*std::cos(4*Pi*n/(Taps-1));
    double sinc=std::abs(t)<1e-12?1.:std::sin(Pi*t)/(Pi*t);kernel[p][n]=float(win*sinc);sum+=kernel[p][n];
  }for(int n=0;n<Taps;++n)kernel[p][n]/=float(sum);}
 }
 void tick(float l,float r,float peaks[2]){
   hist[0][w]=l;hist[1][w]=r;peaks[0]=std::abs(l);peaks[1]=std::abs(r);
   // unroll two channels and use split circular index, no modulo in tap loop
   for(int p=1;p<Phases;++p){float a=0,b=0;int idx=w;for(int n=0;n<Taps;++n){
    float k=kernel[p][n];a+=hist[0][idx]*k;b+=hist[1][idx]*k;if(--idx<0)idx=Taps-1;
   }peaks[0]=std::max(peaks[0],std::abs(a));peaks[1]=std::max(peaks[1],std::abs(b));}
   if(++w==Taps)w=0;
 }
};
// Amortized O(1) running peak of most recent N+1 samples.
struct PeakWindow {float value[Grid]{};uint64_t time[Grid]{},n=0;int head=0,tail=0;
 float tick(float x,int delay){
  while(head!=tail && time[head]+uint64_t(delay)<n)head=(head+1)&(Grid-1);
  while(head!=tail){int prev=(tail-1)&(Grid-1);if(value[prev]>x)break;tail=prev;}
  value[tail]=x;time[tail]=n++;tail=(tail+1)&(Grid-1);return value[head];
 }
};
struct Limit {
 PeakWindow win[2]; float buf[2][Look]{}; float gain[2]{1,1};unsigned i=0;float gr=0;
 void tick(float l,float r,float peakL,float peakR,float cap,float release,float attack,float link,float& ol,float& orr){
   const float now[2]={l,r};float pk[2]={win[0].tick(peakL,Look),win[1].tick(peakR,Look)};
   float common=std::max(pk[0],pk[1]);float output[2];gr=0;
   for(int c=0;c<2;++c){float det=pk[c]+link*(common-pk[c]);float desired=std::min(1.f,cap/std::max(det,1e-12f));
    gain[c]+=(desired-gain[c])*(desired<gain[c]?attack:release);
    float delayed=buf[c][i];buf[c][i]=now[c];
    // Bounded emergency correction uses the buffered sample itself. Stereo-linked
    // stage applies the common emergency gain below, leaving stereo centre intact.
    output[c]=delayed;
   }
   float capL=cap/std::max(std::abs(output[0]),1e-12f),capR=cap/std::max(std::abs(output[1]),1e-12f);
   float minCap=std::min(capL,capR),applyL=std::min(gain[0],capL+link*(minCap-capL)),applyR=std::min(gain[1],capR+link*(minCap-capR));
   ol=output[0]*applyL;orr=output[1]*applyR;gr=1-std::min(applyL,applyR);if(++i==Look)i=0;
 }
};
struct Params {
 float input=0,ceiling=-1,release=100,target=-12,amount=70,link=100,transient=70;
 bool automatic=false,bypass=false,match=false;int profile=0;
 float cross[4]{120,500,2000,6500}, trim[5]{},threshold[5]{-3,-3,-3,-3,-3},rel[5]{140,110,85,65,50};
 int solo=0; // 0 all; 1..5 corresponding band
};
struct Meter {float in[2]{},out[2]{},tp[2]{},gr[5]{},energy[5]{},fix[5]{},finalGR=0,loud=-70,shortLoud=-70,drive=0,confidence=0,crest=0,correlation=0;};
struct Master {
 float sr=48000;Params p;Bank bank;XCoef x[4];float fc[4]{120,500,2000,6500};
 Limit band[5],final;Recon detector,outputRecon;Loud inputLoud,outputLoud;
 float raw[2][Latency]{},bandFix[5]{},smTrim[5]{1,1,1,1,1},autoDrive=0,autoMix=0,smInput=1,smCeil=lin(-1.6f),bypass=0,match=0,soloMix[5]{1,1,1,1,1};
 float peak[2]{},peakOut[2]{},peakTP[2]{},gr[5]{},endGR=0,peakInput=0,conf=0;
 double ene[5]{},lrE[3]{},fullE=0;float cap[5]{},rel[5]{},trim[5]{1,1,1,1,1},targetMix=0,attack=0,energyCoeff=0,peakDecay=0,smo=0,relFinal=0,autoRate=0,center=1,driveTarget=1,trimTarget[5]{1,1,1,1,1};
 int rawI=0,analysisCounter=0,coCounter=0;unsigned long long frames=0;Meter meter;
 void prepare(float rate){
    sr=clamp(rate,16000,192000);inputLoud.prepare(sr);outputLoud.prepare(sr);detector.prepare();outputRecon.prepare();
    energyCoeff=coeff(1.4f,sr);peakDecay=1-coeff(.65f,sr);smo=coeff(.018f,sr);attack=coeff(.00045f,sr);autoRate=coeff(.7f,sr);
    for(int b=0;b<Cross;++b){fc[b]=p.cross[b];x[b]=lr(fc[b],sr);}update(p);
 }
 void reset(){float rate=sr;Params settings=p;*this=Master{};p=settings;prepare(rate);}
 void update(const Params& v){p=v;targetMix=p.automatic?1:0;relFinal=coeff(p.release*.001f,sr);
  for(int b=0;b<5;++b){cap[b]=lin(p.threshold[b]);rel[b]=coeff(p.rel[b]*.001f,sr);trim[b]=lin(p.trim[b]);}
  center=lin(p.input);smCeil=lin(p.ceiling-.60f);
 }
 void analyse(){
  // Robust relative-to-programme correction, never arbitrary flat-spectrum EQ.
  // The three profiles specify only broad energy anchors; a +/-3.5 dB deadband
  // protects intentional arrangement/voicing. Only occupied bands can be raised.
  static const float anchors[3][5]={{.20f,.28f,.26f,.16f,.10f},{.34f,.25f,.19f,.13f,.09f},{.18f,.24f,.30f,.18f,.10f}};
  double sum=0;for(double e:ene)sum+=e;
  float loud=inputLoud.shortTerm(),crest=clamp(db(peakInput)-powerDb(fullE),0,40);
  bool signal=fullE>1e-7 && loud>-55 && frames>uint64_t(.5f*sr);
  float evidence=signal?clamp((loud+55)/18,0,1):0;
  // Programme confidence rises gradually; resets slowly in breaks.
  conf+=(evidence-conf)*(evidence>conf?.055f:.015f);
  float scale=p.amount*.01f*conf;
  float proposed[5]{};float mean=0,weight=0;
  for(int b=0;b<5;++b){
    float share=float(ene[b]/std::max(sum,1e-18));
    float ratio=powerDb(std::max(share,1e-9f)/anchors[std::min(2,std::max(0,p.profile))][b]);
    float outside=std::copysign(std::max(0.f,std::abs(ratio)-3.5f),ratio);
    // Deep spectral holes are likely intentional or just absent instruments.
    float v=clamp(-.32f*outside,-2.5f,1.5f);if(share<.012f && v>0)v=0;
    proposed[b]=v;mean+=share*v;weight+=share;
  }
  float avg=mean/std::max(.001f,weight);
  for(int b=0;b<5;++b){float want=signal?clamp(proposed[b]-avg,-2.5f,1.5f)*scale:0;
    bandFix[b]+=(want-bandFix[b])*.035f;
  }
  // Feed-forward input K loudness target; crest guard limits how aggressively
  // the algorithm pushes a transient-heavy source. Persistent final reduction
  // reduces allowable boost. No upward chase of silence.
  float desired=signal?clamp(p.target-loud-p.input,-6,12):0;
  float guard=std::max(0.f,crest-12.f)*.35f*p.transient*.01f;
  if(desired>0)desired=std::max(0.f,desired-guard-std::max(0.f,-db(std::max(.001f,1-endGR))-2.f)*.5f);
  desired*=scale;autoDrive+=(desired-autoDrive)*(signal?.020f:.006f);
 }
 void tick(float inL,float inR,float& oL,float& oR){
  inL=finite(inL);inR=finite(inR);++frames;inputLoud.tick(inL,inR);
  fullE+=energyCoeff*(.5*(double(inL)*inL+double(inR)*inR)-fullE);
  float inputPk=std::max(std::abs(inL),std::abs(inR));peakInput=std::max(inputPk,peakInput*peakDecay);
  peak[0]=std::max(std::abs(inL),peak[0]*peakDecay);peak[1]=std::max(std::abs(inR),peak[1]*peakDecay);
  if(++coCounter>=64){coCounter=0;for(int b=0;b<Cross;++b){float f=clamp(p.cross[b],20,sr*.44f);if(std::abs(f-fc[b])>.02f){fc[b]+=.035f*(f-fc[b]);x[b]=lr(fc[b],sr);}}driveTarget=lin(autoDrive*autoMix);for(int b=0;b<5;++b)trimTarget[b]=trim[b]*lin(bandFix[b]*autoMix);}
  autoMix+=smo*(targetMix-autoMix);
  smInput+=smo*(center*driveTarget-smInput);bypass+=smo*((p.bypass?1.f:0.f)-bypass);match+=smo*((p.match?1.f:0.f)-match);
  // Analyse un-driven band energy so automatic gain doesn't chase itself.
  float split[2][Bands];bank.tick(inL,inR,x,split);float left=0,right=0;
  if(++analysisCounter>=1024){analysisCounter=0;analyse();}
  float stereoLink=p.link*.01f;
  for(int b=0;b<5;++b){
   float l=split[0][b],r=split[1][b];ene[b]+=energyCoeff*(.5*(double(l)*l+double(r)*r)-ene[b]);
   // Spectral correction is applied gradually with trim, before detection.
   smTrim[b]+=smo*(trimTarget[b]-smTrim[b]);l*=smTrim[b]*smInput;r*=smTrim[b]*smInput;
   float a,z;band[b].tick(l,r,std::abs(l),std::abs(r),cap[b],rel[b],attack,stereoLink,a,z);
   gr[b]=std::max(band[b].gr,gr[b]*peakDecay);
   soloMix[b]+=smo*((p.solo==0||p.solo==b+1?1.f:0.f)-soloMix[b]);left+=a*soloMix[b];right+=z*soloMix[b];
  }
  // Master gain-match is an audition mode, compensating positive input/auto drive
  // BEFORE final limiting, so it can never increase the output ceiling.
  float gm=1-match*(1-1/std::max(1.f,smInput));left*=gm;right*=gm;
  float peaks[2];detector.tick(left,right,peaks);float a,z;
  final.tick(left,right,peaks[0],peaks[1],smCeil,relFinal,attack,1,a,z);endGR=std::max(final.gr,endGR*peakDecay);
  float dl=raw[0][rawI],dr=raw[1][rawI];raw[0][rawI]=inL;raw[1][rawI]=inR;if(++rawI==Latency)rawI=0;
  // Actual latency-aligned bypass; bypass intentionally does not enforce ceiling.
  oL=a+(dl-a)*bypass;oR=z+(dr-z)*bypass;
  peakOut[0]=std::max(std::abs(oL),peakOut[0]*peakDecay);peakOut[1]=std::max(std::abs(oR),peakOut[1]*peakDecay);
  float pp[2];outputRecon.tick(oL,oR,pp);for(int i=0;i<2;++i)peakTP[i]=std::max(pp[i],peakTP[i]*peakDecay);
  outputLoud.tick(oL,oR);lrE[0]+=energyCoeff*(double(oL)*oL-lrE[0]);lrE[1]+=energyCoeff*(double(oR)*oR-lrE[1]);lrE[2]+=energyCoeff*(double(oL)*oR-lrE[2]);
 }
 Meter snapshot(){
   Meter m;for(int i=0;i<2;++i){m.in[i]=db(peak[i]);m.out[i]=db(peakOut[i]);m.tp[i]=db(peakTP[i]);}
   for(int b=0;b<5;++b){m.gr[b]=-db(std::max(.001f,1-gr[b]));m.energy[b]=powerDb(ene[b]);m.fix[b]=autoMix*bandFix[b];}
   m.finalGR=-db(std::max(.001f,1-endGR));m.loud=outputLoud.inst();m.shortLoud=outputLoud.shortTerm();
   m.drive=autoDrive*autoMix;m.confidence=100*conf*autoMix;m.crest=clamp(db(peakInput)-powerDb(fullE),0,40);
   m.correlation=clamp(float(lrE[2]/std::sqrt(std::max(1e-20,lrE[0]*lrE[1]))),-1,1);return m;
 }
};
} // namespace ajav

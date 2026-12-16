#include "mpc_plugin.h"   // ABI and host parameter plumbing ONLY
#include "MasterDSP.h"   // all audio processing is original Ajav C++
#include <string>
using namespace ajav;
enum P {Input,Ceiling,Release,Auto,Target,Amount,Profile,Link,Transient,Bypass,Match,Solo,
 Cross1,Cross2,Cross3,Cross4,Trim1,Trim2,Trim3,Trim4,Trim5,Thresh1,Thresh2,Thresh3,Thresh4,Thresh5,
 Rel1,Rel2,Rel3,Rel4,Rel5,EditCount};
enum T {InL=EditCount,InR,OutL,OutR,TPL,TPR,GR1,GR2,GR3,GR4,GR5,Energy1,Energy2,Energy3,Energy4,Energy5,
 Fix1,Fix2,Fix3,Fix4,Fix5,FinalGR,LoudMeter,ShortLoud,AutoDrive,Confidence,Crest,Corr,ParamCount};
class AjavLimiterMB final: public mpc::Plugin {
 Master engine_; int refresh_=0;
 static mpc::PluginInfo info(){mpc::PluginInfo i;i.name="AjavLimiterMB";i.vendor="Ajav";i.uniqueId=MPC_FOURCC('A','L','M','B');i.version=1100;i.isInstrument=false;i.numInputs=2;i.numOutputs=2;i.latencySamples=Latency;return i;}
 void meter(const char* id,const char* name,float min,float max,float def,const char* unit,int decimals=1){
  auto p=mpc::floatParam(id,name,min,max,def,unit,decimals);p.automatable=false;addParam(p);
 }
 void program(const char* name,std::initializer_list<std::pair<int,float>> vals){
  std::vector<float> v;for(int i=0;i<numParams();++i)v.push_back(param(i).def);
  for(auto [i,f]:vals)v[i]=f;addProgram(name,v);
 }
 public:
 AjavLimiterMB():mpc::Plugin(info()){
  using namespace mpc;
  addParam(floatParam("input","Input Gain",-12,18,0,"dB",1));
  addParam(floatParam("ceiling","Ceiling",-6,-.1f,-1,"dB",1));
  addParam(logParam("release","Release",15,800,100,"ms",0));
  addParam(boolParam("auto","Auto Master",false));
  addParam(floatParam("target","Target",-20,-8,-12,"LU",1));
  addParam(floatParam("amount","Amount",0,100,70,"%",0));
  addParam(choiceParam("profile","Style",{"Balanced","Trap","Dynamic"},0));
  addParam(floatParam("link","Stereo Link",0,100,100,"%",0));
  addParam(floatParam("transient","Punch Guard",0,100,70,"%",0));
  addParam(boolParam("bypass","Bypass",false));
  addParam(boolParam("match","Gain Match",false));
  addParam(choiceParam("solo","Band Solo",{"All","Sub","Low","Mid","Presence","Air"},0));
  addParam(logParam("cross1","Sub / Low",60,200,120,"Hz",0));
  addParam(logParam("cross2","Low / Mid",300,800,500,"Hz",0));
  addParam(logParam("cross3","Mid / Pres",1200,3500,2000,"Hz",0));
  addParam(logParam("cross4","Pres / Air",4500,10000,6500,"Hz",0));
  const char* labels[]={"Sub","Low","Mid","Presence","Air"};
  const float rs[]={140,110,85,65,50};
  for(int b=0;b<5;++b)addParam(floatParam(("trim"+std::to_string(b)).c_str(),(std::string(labels[b])+" Trim").c_str(),-12,12,0,"dB",1));
  for(int b=0;b<5;++b)addParam(floatParam(("thresh"+std::to_string(b)).c_str(),(std::string(labels[b])+" Limit").c_str(),-24,0,-3,"dB",1));
  for(int b=0;b<5;++b)addParam(logParam(("rel"+std::to_string(b)).c_str(),(std::string(labels[b])+" Rel").c_str(),15,800,rs[b],"ms",0));
  meter("inl","Input L",-60,6,-60,"dBFS");meter("inr","Input R",-60,6,-60,"dBFS");
  meter("outl","Output L",-60,0,-60,"dBFS");meter("outr","Output R",-60,0,-60,"dBFS");
  meter("tpl","Recon Peak L",-60,3,-60,"dB");meter("tpr","Recon Peak R",-60,3,-60,"dB");
  for(int b=0;b<5;++b)meter(("gr"+std::to_string(b)).c_str(),(std::string(labels[b])+" GR").c_str(),0,24,0,"dB");
  for(int b=0;b<5;++b)meter(("energy"+std::to_string(b)).c_str(),(std::string(labels[b])+" RMS").c_str(),-60,0,-60,"dBFS");
  for(int b=0;b<5;++b)meter(("fix"+std::to_string(b)).c_str(),(std::string(labels[b])+" Auto").c_str(),-2.5f,1.5f,0,"dB");
  meter("finalgr","Final GR",0,24,0,"dB");
  meter("loud","K Loudness",-60,0,-60,"LU");meter("shortloud","K Short",-60,0,-60,"LU");
  meter("autodrive","Auto Drive",-6,12,0,"dB");meter("confidence","Confidence",0,100,0,"%");
  meter("crest","Input Crest",0,40,0,"dB");meter("corr","Correlation",-1,1,0,"");
  program("Transparent",{});program("Trap Master",{{Auto,1},{Profile,1},{Target,-10},{Amount,80},{Transient,85},{Ceiling,-1.2f}});
  program("Streaming Balanced",{{Auto,1},{Target,-14},{Amount,70},{Release,120}});
  program("Punch Preserve",{{Auto,1},{Profile,2},{Target,-14},{Transient,100},{Release,60}});
  program("Dense Master",{{Auto,1},{Target,-9},{Amount,85},{Transient,35},{Release,90}});
  program("Clean Headroom",{{Ceiling,-2},{Input,-2},{Release,180}});
 }
 void prepare(double sr,int)override{engine_.prepare(float(sr));}
 void reset()override{engine_.reset();refresh_=0;}
 void process(mpc::ProcessContext& c)override{
  Params p;p.input=get(Input);p.ceiling=get(Ceiling);p.release=get(Release);p.automatic=getBool(Auto);p.target=get(Target);p.amount=get(Amount);p.profile=getInt(Profile);
  p.link=get(Link);p.transient=get(Transient);p.bypass=getBool(Bypass);p.match=getBool(Match);p.solo=getInt(Solo);
  for(int j=0;j<4;++j)p.cross[j]=get(Cross1+j);
  for(int b=0;b<5;++b){p.trim[b]=get(Trim1+b);p.threshold[b]=get(Thresh1+b);p.rel[b]=get(Rel1+b);}
  engine_.update(p);
  for(int i=0;i<c.numFrames;++i){float l=c.numInputs>0&&c.inputs[0]?c.inputs[0][i]:0;float r=c.numInputs>1&&c.inputs[1]?c.inputs[1][i]:l;float a,z;engine_.tick(l,r,a,z);if(c.numOutputs>0)c.outputs[0][i]=a;if(c.numOutputs>1)c.outputs[1][i]=z;}
  refresh_+=c.numFrames;int interval=std::max(1,int(engine_.sr/30));
  if(refresh_>=interval){refresh_%=interval;auto m=engine_.snapshot();
   for(int j=0;j<2;++j){set(InL+j,m.in[j]);set(OutL+j,m.out[j]);set(TPL+j,m.tp[j]);}
   for(int b=0;b<5;++b){set(GR1+b,m.gr[b]);set(Energy1+b,m.energy[b]);set(Fix1+b,m.fix[b]);}
   set(FinalGR,m.finalGR);set(LoudMeter,m.loud);set(ShortLoud,m.shortLoud);set(AutoDrive,m.drive);set(Confidence,m.confidence);set(Crest,m.crest);set(Corr,m.correlation);
  }
 }
};
MPC_PLUGIN_ENTRY(AjavLimiterMB)

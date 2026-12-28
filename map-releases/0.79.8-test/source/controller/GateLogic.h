#pragma once
#include <cmath>
#include <algorithm>
namespace gate_logic {
struct Gate { unsigned long long ids[4]; double x,y,z,yaw; bool initiallyOpen; };
struct State { float progress=0.f, hold=0.f; };
inline bool vehicleInGateZone(const Gate& g,double x,double y,double z){
 const double dx=x-g.x,dz=z-g.z;
 const double transverse=std::cos(g.yaw)*dx-std::sin(g.yaw)*dz;
 const double inward=std::sin(g.yaw)*dx+std::cos(g.yaw)*dz;
 return std::abs(transverse)<2.35 && inward>-10.5 && inward<6.0 && std::abs(y-(g.y-3.8))<2.8;
}
inline void init(State& s,const Gate& g){s.progress=g.initiallyOpen?1.f:0.f;s.hold=g.initiallyOpen?12.f:0.f;}
inline void step(State& s,bool present,bool holdOpen,float delta){
 const float dt=(std::max)(0.f,(std::min)(delta,.25f));
 if(present || holdOpen)s.hold=5.f;
 else s.hold=(std::max)(0.f,s.hold-dt);
 const bool open=present||holdOpen||s.hold>0.f;
 const float speed=open?1.f/1.6f:1.f/2.f;
 s.progress=(std::max)(0.f,(std::min)(1.f,s.progress+(open?1.f:-1.f)*dt*speed));
}
struct PanelPose { double x,y,z,yaw; };
inline PanelPose panelPose(const Gate& g,unsigned panel,double progress){
 const double L=.955;
 const double side=panel<2?1.:-1.;
 const bool inner=panel%2!=0;
 const double theta=1.413716694115407*(progress*progress*(3.-2.*progress)); // 81 degrees; clearance between folded leaves
 const double lx=side*(-2.*L+(inner?1.5:.5)*L*std::cos(theta));
 const double lz=-.5*L*std::sin(theta);
 const double cy=std::cos(g.yaw),sy=std::sin(g.yaw);
 return {g.x+cy*lx+sy*lz,g.y,g.z-sy*lx+cy*lz,g.yaw+side*(inner?-1.:1.)*theta};
}
}

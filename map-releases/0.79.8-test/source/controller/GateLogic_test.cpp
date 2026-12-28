#ifdef _WIN32
#include <windows.h>
#endif
// Legacy Windows headers may define these names as macros.
#ifndef near
#define near
#endif
#ifndef far
#define far
#endif
#include "GateData.h"
#include <cassert>
#include <cstdio>
int main(){
 assert(sizeof(GATES)/sizeof(GATES[0])==29);
 unsigned opened=0;
 for(const auto& g:GATES){
  gate_logic::State s;gate_logic::init(s,g);
  if(g.initiallyOpen)++opened;
  assert(gate_logic::vehicleInGateZone(g,g.x,g.y-3.8,g.z));
  assert(gate_logic::vehicleInGateZone(g,g.x-9*std::sin(g.yaw),g.y-3.8,g.z-9*std::cos(g.yaw)));
  assert(!gate_logic::vehicleInGateZone(g,g.x+5*std::cos(g.yaw),g.y-3.8,g.z-5*std::sin(g.yaw)));
  for(int n=0;n<20;++n)gate_logic::step(s,true,false,.1f);
  assert(s.progress==1.f);
  // Check that two pairs are connected, upright and fold toward exterior, never inward.
  for(int n=0;n<=100;++n){
   const double progress=n/100.;
   for(unsigned j=0;j<4;++j){
    const auto p=gate_logic::panelPose(g,j,progress);
    const double dx=p.x-g.x,dz=p.z-g.z;
    assert(std::abs(p.y-g.y)<1.e-9);
    assert(std::sin(g.yaw)*dx+std::cos(g.yaw)*dz<=1.e-8);
   }
   for(unsigned side=0;side<2;++side){
    const auto a=gate_logic::panelPose(g,side*2,progress);
    const auto b=gate_logic::panelPose(g,side*2+1,progress);
    const double d=side==0?1.:-1.;
    const double ax=a.x+d*.955*.5*std::cos(a.yaw);
    const double az=a.z-d*.955*.5*std::sin(a.yaw);
    const double bx=b.x-d*.955*.5*std::cos(b.yaw);
    const double bz=b.z+d*.955*.5*std::sin(b.yaw);
    assert(std::abs(ax-bx)<1.e-8&&std::abs(az-bz)<1.e-8);
   }
  }
  for(int n=0;n<45;++n)gate_logic::step(s,false,false,.1f);
  assert(s.progress==1.f);
  for(int n=0;n<40;++n)gate_logic::step(s,false,false,.1f);
  assert(s.progress==0.f);
  for(int n=0;n<20;++n)gate_logic::step(s,false,true,.1f);
  assert(s.progress==1.f);
 }
 assert(opened==8);puts("29 gates / 116 folding panels: outward motion, hinge continuity, detection, hold, closing OK");
}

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
  assert(s.progress==1.f&&std::abs(gate_logic::angle(s)+1.57079632679)<1e-8);
  for(int n=0;n<45;++n)gate_logic::step(s,false,false,.1f);
  assert(s.progress==1.f);
  for(int n=0;n<40;++n)gate_logic::step(s,false,false,.1f);
  assert(s.progress==0.f);
  for(int n=0;n<20;++n)gate_logic::step(s,false,true,.1f);
  assert(s.progress==1.f);
 }
 assert(opened==8);puts("29 gates: detection, opening, hold, closing, manual override OK");
}

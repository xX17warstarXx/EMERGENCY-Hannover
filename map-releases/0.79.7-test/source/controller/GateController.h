#pragma once
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#pragma comment(lib,"user32.lib")
#include <em5/plugin/Jobs.h>
#include <em5/plugin/Messages.h>
#include <em5/component/vehicle/RoadVehicleComponent.h>
#include <qsf/QsfHelper.h>
#include <qsf/map/Map.h>
#include <qsf/map/Entity.h>
#include <qsf/map/query/ComponentMapQuery.h>
#include <qsf/component/base/TransformComponent.h>
#include <qsf/job/JobProxy.h>
#include <qsf/job/JobArguments.h>
#include <qsf/message/MessageProxy.h>
#include <qsf/message/MessageConfiguration.h>
#include <boost/bind.hpp>
#include <glm/gtc/quaternion.hpp>
#include <fstream>
#include <string>
#include <cmath>
#include "GateData.h"
// The SDK enables BOOST_ENABLE_ASSERT_HANDLER; provide the two handlers in
// this single translation unit rather than linking a missing Boost binary.
#include <stdexcept>
namespace boost {
 void assertion_failed(char const* expression,char const*,char const*,long) {
  throw std::logic_error(expression ? expression : "Boost assertion");
 }
 void assertion_failed_msg(char const* expression,char const* message,char const*,char const*,long) {
  throw std::logic_error(message ? message : (expression ? expression : "Boost assertion"));
 }
}

namespace {
struct HannoverGateController {
 qsf::MessageProxy startMsg, endMsg;
 qsf::JobProxy job;
 enum { COUNT=sizeof(GATES)/sizeof(GATES[0]) };
 gate_logic::State state[COUNT];
 bool manualOpen=false, lastOpen=false, lastAuto=false;
 float refresh=0.f;
 bool occupied[COUNT]={};
 void log(const char* line){
  wchar_t dir[MAX_PATH+1]={};DWORD n=GetTempPathW(MAX_PATH,dir);
  if(n && n<MAX_PATH) { std::ofstream out((std::wstring(dir)+L"Hannover-0797-Tore.log").c_str(),std::ios::app);out<<line<<std::endl; }
 }
 void init(){
  startMsg.registerAt(qsf::MessageConfiguration(em5::Messages::GAME_STARTUP_FINISHED),boost::bind(&HannoverGateController::start,this,_1));
  endMsg.registerAt(qsf::MessageConfiguration(em5::Messages::GAME_SHUTDOWN_STARTING),boost::bind(&HannoverGateController::stop,this,_1));
  log("0.79.7 gate plugin registered");
 }
 void start(const qsf::MessageParameters&){
  job.unregister();manualOpen=lastOpen=lastAuto=false;refresh=0.f;
  for(unsigned i=0;i<COUNT;++i){gate_logic::init(state[i],GATES[i]);occupied[i]=false;}
  job.registerAt(em5::Jobs::SIMULATION_LOGIC,boost::bind(&HannoverGateController::tick,this,_1));
  log("game start: gate job registered");
 }
 void stop(const qsf::MessageParameters&){job.unregister();}
 void tick(const qsf::JobArguments& args){
  try{
   qsf::Map& map=QSF_MAINMAP;
   if(map.getGlobalAssetId()!=2109877558ULL)return;
   DWORD process=0;GetWindowThreadProcessId(GetForegroundWindow(),&process);
   const bool active=process==GetCurrentProcessId();
   const bool ctrl=active&&(GetAsyncKeyState(VK_CONTROL)&0x8000);
   const bool open=ctrl&&(GetAsyncKeyState(VK_F8)&0x8000);
   const bool automatic=ctrl&&(GetAsyncKeyState(VK_F9)&0x8000);
   if(open&&!lastOpen){manualOpen=true;log("manual: all gates open");}
   if(automatic&&!lastAuto){manualOpen=false;log("automatic: individual gate proximity");}
   lastOpen=open;lastAuto=automatic;
   const float dt=args.getSecondsPassed();
   refresh-=dt;
   if(refresh<=0.f){
    refresh=.18f;for(unsigned i=0;i<COUNT;++i)occupied[i]=false;
    const auto& vehicles=qsf::ComponentMapQuery(map).getAllInstances<em5::RoadVehicleComponent>();
    for(auto* v:vehicles){
     if(!v)continue;
     auto* t=v->getEntity().getComponent<qsf::TransformComponent>();if(!t)continue;
     const auto& p=t->getPosition();
     if(std::abs(p.x+1209.f)>110.f||std::abs(p.z+504.f)>110.f)continue;
     for(unsigned i=0;i<COUNT;++i)if(gate_logic::vehicleInGateZone(GATES[i],p.x,p.y,p.z))occupied[i]=true;
    }
   }
   for(unsigned i=0;i<COUNT;++i){
    const auto& g=GATES[i];auto* e=map.getEntityById(g.id);if(!e)continue;
    auto* t=e->getComponent<qsf::TransformComponent>();if(!t)continue;
    const auto& p=t->getPosition();
    if(std::abs(p.x-g.x)>.15||std::abs(p.y-g.y)>.15||std::abs(p.z-g.z)>.15)continue;
    const float before=state[i].progress;gate_logic::step(state[i],occupied[i],manualOpen,dt);
    if(before==state[i].progress)continue;
    const double cy=std::cos(g.yaw*.5),sy=std::sin(g.yaw*.5);
    const double a=gate_logic::angle(state[i])*.5,cx=std::cos(a),sx=std::sin(a);
    t->setRotation(glm::quat(float(cy*cx),float(cy*sx),float(sy*cx),float(-sy*sx)));
   }
  }catch(...){job.unregister();log("ERROR: gate job suspended; map retained");}
 }
 ~HannoverGateController(){job.unregister();startMsg.unregister();endMsg.unregister();}
};
HannoverGateController* gateController=nullptr;
bool startGates(){if(gateController)return true;gateController=new HannoverGateController();gateController->init();return true;}
void stopGates(){delete gateController;gateController=nullptr;}
}

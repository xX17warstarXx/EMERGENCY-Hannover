#pragma once
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
// WinGDI defines TRANSPARENT as an integer. QSF exposes Color4::TRANSPARENT.
// Shield ALL SDK headers, including the transitive Game/Player headers.
#pragma push_macro("TRANSPARENT")
#undef TRANSPARENT
#include <em5/plugin/Jobs.h>
#include <em5/plugin/Messages.h>
#include <em5/game/Game.h>
#include <em5/game/player/Player.h>
#include <em5/game/player/PlayerManager.h>
#include <em5/game/units/UnitPool.h>
#include <em5/game/units/OrderInfo.h>
#include <em5/game/selection/SelectionManager.h>
#include <em5/command/mode/OrderUnitCommandMode.h>
#include <em5/component/spawnpoint/UnitSpawnPointComponent.h>
#include <em5/component/vehicle/RoadVehicleComponent.h>
#include <em5/map/EntityHelper.h>
#include <qsf/QsfHelper.h>
#include <qsf/map/Map.h>
#include <qsf/map/Entity.h>
#include <qsf/map/query/ComponentMapQuery.h>
#include <qsf/component/base/TransformComponent.h>
#include <qsf/component/base/MetadataComponent.h>
#include <qsf/job/JobProxy.h>
#include <qsf/job/JobArguments.h>
#include <qsf/message/MessageProxy.h>
#include <qsf/message/MessageConfiguration.h>
#include <boost/bind.hpp>
#include <glm/gtc/quaternion.hpp>
#pragma warning(push)
#pragma warning(disable: 4244 4267 4251 4275 4800 4996)
#include <em5/gui/EmergencyGui.h>
#include <em5/gui/IngameHud.h>
#include <em5/gui/hud/vehicle/VehicleOrderBar.h>
#include <em5/gui/hud/vehicle/VehicleSelectionWindow.h>
#include <em5/gui/hud/vehicle/VehicleOrderWindow.h>
#include <qsf/gui/GuiContext.h>
#include <Rocket/Core/Context.h>
#include <Rocket/Core/ElementDocument.h>
#include <Rocket/Core/Event.h>
#include <Rocket/Core/EventListener.h>
#pragma warning(pop)
#include <string>
#include <vector>
#include <set>
#include <fstream>
#include <cmath>
#include <algorithm>
#include <deque>
#include <cstdlib>
#include "FleetData.h"
namespace {
struct HannoverDispatch : Rocket::Core::EventListener {
 qsf::MessageProxy startMsg,endMsg;
 qsf::JobProxy job;
 typedef unsigned long long Id;
 struct State { Id marker=0, unit=0; bool selected=false, blocked=false; };
 State states[SLOT_COUNT];
 Rocket::Core::ElementDocument* doc=nullptr;
 bool expanded=true, stockHidden=false, keywords=false, failed=false;
 unsigned tab=0,page=0;
 int pending=-1;
 float elapsed=0,refresh=0;
 std::set<Id> prior;
 std::deque<unsigned> queue;
 std::string action, cache, info, filter;
 std::vector<std::string> seenOrders;
 void log(const std::string& line) {
  wchar_t dir[MAX_PATH+1]={};DWORD n=GetTempPathW(MAX_PATH,dir);
  if(n && n<MAX_PATH) { std::ofstream out((std::wstring(dir)+L"Hannover-080-Alarmierung.log").c_str(), std::ios::app);out<<line<<std::endl; }
 }
 void init(){
  startMsg.registerAt(qsf::MessageConfiguration(em5::Messages::GAME_STARTUP_FINISHED),boost::bind(&HannoverDispatch::start,this,_1));
  endMsg.registerAt(qsf::MessageConfiguration(em5::Messages::GAME_SHUTDOWN_STARTING),boost::bind(&HannoverDispatch::stop,this,_1));
  log("dispatch registered");
 }
 void start(const qsf::MessageParameters&){
  job.unregister();reset();job.registerAt(em5::Jobs::SIMULATION_LOGIC,boost::bind(&HannoverDispatch::tick,this,_1));
 }
 void reset(){ for(unsigned i=0;i<SLOT_COUNT;++i)states[i]=State();pending=-1;queue.clear();prior.clear();seenOrders.clear();expanded=true;keywords=false;failed=false;tab=page=0;filter.clear();info.clear();cache.clear();action.clear();refresh=0; }
 void ProcessEvent(Rocket::Core::Event& ev) override {
  for(auto* e=ev.GetTargetElement();e&&e!=doc;e=e->GetParentNode()){
   std::string id=e->GetId().CString();if(!id.empty()&&id!="panel"){if(action.empty())action=id;ev.StopPropagation();return;}
  }
 }
 void stock(bool show){
  auto* hud=em5::EmergencyGui::getInstanceSafe().tryGetIngameHud();if(!hud)return;
  auto* bar=hud->getVehicleOrderBar();if(!bar)return;
  auto* b=bar->getRocketCoreElementDocument();
  auto* s=hud->getVehicleSelectionWindow().getRocketCoreElementDocument();
  auto* w=hud->getVehicleOrderWindow().getRocketCoreElementDocument();
  if(!b||!s||!w)return;
  if(show) { b->RemoveProperty("display");s->RemoveProperty("display");w->RemoveProperty("display");stockHidden=false; }
  else {
   hud->getVehicleSelectionWindow().hide();hud->getVehicleOrderWindow().hide();
   b->SetProperty("display","none");s->SetProperty("display","none");w->SetProperty("display","none");stockHidden=true;
  }
 }
 void close(){if(doc){doc->RemoveEventListener("click",this);doc->Close();doc->RemoveReference();doc=nullptr;}cache.clear();}
 void stop(const qsf::MessageParameters&){job.unregister();close();stockHidden=false;reset();}
 ~HannoverDispatch(){job.unregister();startMsg.unregister();endMsg.unregister();}
 static glm::vec3 pos(unsigned i){const auto& s=FLEET[i];return glm::vec3(s.x,s.y,s.z);}
 static glm::quat rot(unsigned i){const float y=FLEET[i].yaw;return glm::quat(std::cos(y*.5f),0.f,std::sin(y*.5f),0.f);}
 static bool matches(const std::string& keys,const std::string& n){return ("|"+keys+"|").find("|"+n+"|")!=std::string::npos;}
 const em5::OrderInfo* resolve(unsigned i,const std::vector<const em5::OrderInfo*>& orders){
  std::string keys=FLEET[i].keys;
  while(!keys.empty()){ auto sep=keys.find('|');const auto key=keys.substr(0,sep);for(const auto* o:orders)if(o&&o->getName()==key&&o->getPrefab().isValid())return o;if(sep==std::string::npos)break;keys.erase(0,sep+1); }
  return nullptr;
 }
 bool marker(qsf::Map& map,unsigned i,const em5::OrderInfo* o){
  auto& state=states[i];auto* e=state.marker?map.getEntityById(state.marker):nullptr;
  if(!e){
   const std::string name=std::string("H080_")+FLEET[i].call;
   for(auto* m:qsf::ComponentMapQuery(map).getAllInstances<qsf::MetadataComponent>()){
    if(m&&m->getName()==name){log("Saved dispatch marker found; use new game for test");return false;}
   }
   if(!e)e=map.createEntity();if(!e)return false;state.marker=e->getId();
  }
  auto* tr=e->getOrCreateComponent<qsf::TransformComponent>();
  auto* m=e->getOrCreateComponent<qsf::MetadataComponent>();
  auto* p=e->getOrCreateComponent<em5::UnitSpawnPointComponent>();
  if(!tr||!m||!p)return false;
  tr->setPositionAndRotation(pos(i),rot(i));m->setName(std::string("H080_")+FLEET[i].call);
  p->setUnitSpawnPointType(em5::UnitSpawnPointComponent::UNITSPAWNPOINTTYPE_ENTRY);
  // A marker with missing prefab cannot match a stock vehicle.
  p->setUnitList({o?o->getName():("H080_UNMAPPED_"+std::to_string(i))});
  return true;
 }
 bool freeBay(qsf::Map& map,unsigned i){
  const auto p=pos(i);
  for(auto* v:qsf::ComponentMapQuery(map).getAllInstances<em5::RoadVehicleComponent>()){
   if(!v)continue;auto* tr=v->getEntity().getComponent<qsf::TransformComponent>();if(!tr)continue;
   const auto& q=tr->getPosition();const float x=p.x-q.x,z=p.z-q.z;
   if(x*x+z*z<4.2f*4.2f&&std::abs(p.y-q.y)<3.f)return false;
  }return true;
 }
 bool validUnit(qsf::Map& map,Id id){
  auto* e=map.getEntityById(id);return e&&em5::EntityHelper(*e).isSquadVehicle()&&em5::EntityHelper(*e).isUnitFromLocalPlayer();
 }
 void request(qsf::Map& map,em5::Player& player,unsigned i,const em5::OrderInfo* o){
  auto& pool=player.getUnitPool();auto& state=states[i];
  if(state.blocked||state.unit||!o||!pool.isUnitAvailableInHQ(*o)||pool.getNumberInHQ(*o)<=0||pool.getNumberInSpawning(*o)>0||!freeBay(map,i)){
   info=std::string("Nicht bereit: ")+FLEET[i].call+" / Modell, HQ oder Stellplatz pruefen.";queue.clear();return;
  }
  auto* entry=em5::UnitSpawnPointComponent::findUnitSpawnPoint(qsf::StringHash(o->getOrderInfoId()),em5::UnitSpawnPointComponent::UNITSPAWNPOINTTYPE_ENTRY,map,pos(i));
  if(!entry||entry->getEntity().getId()!=state.marker){info="Spawnpunkt nicht eindeutig. Alarmierung abgebrochen.";queue.clear();return;}
  prior.clear();for(auto id:pool.getUnitsInUse(*o))prior.insert(id);
  const glm::quat rotation=rot(i);
  pending=int(i);elapsed=0;
  auto* result=em5::OrderUnitCommandMode::orderUnit(*o,player,o->getStartPersonnelList(),pos(i),&rotation);
  if(!result){state.blocked=true;pending=-1;queue.clear();info="Engine hat Auftrag abgelehnt. Kein automatischer Neuversuch.";log(info);}
  else {info=std::string("Auftrag an Engine: ")+FLEET[i].call;log(info+" / "+o->getName());}
 }
 void poll(qsf::Map& map,em5::Player& player,const std::vector<const em5::OrderInfo*>& orders,float dt){
  if(pending<0)return;unsigned i=unsigned(pending);auto* o=resolve(i,orders);elapsed+=dt;
  if(o){
   std::vector<Id> candidates;
   for(auto id:player.getUnitPool().getUnitsInUse(*o))if(!prior.count(id)&&validUnit(map,id))candidates.push_back(id);
   if(candidates.size()==1){
    auto* e=map.getEntityById(candidates[0]);auto* tr=e->getComponent<qsf::TransformComponent>();
    if(tr){
     const auto p=pos(i),q=tr->getPosition();const float x=p.x-q.x,z=p.z-q.z;
     if(x*x+z*z<12.f*12.f){
      states[i].unit=candidates[0];pending=-1;info=std::string("Fahrzeug erkannt: ")+FLEET[i].call;log(info);return;
     }
    }
   }
   if(candidates.size()>1)elapsed=120.f;
  }
  if(elapsed>90.f){states[i].blocked=true;pending=-1;queue.clear();info="Keine eindeutige Spawn-Bestaetigung. Weitere Auftraege gestoppt.";log(info);}
 }
 static std::string button(const std::string& id,const std::string& label,bool on=false){
  return "<div id='"+id+"' class='btn"+(on?" active":"")+"'>"+label+"</div>";
 }
 bool makeDoc(){
  if(doc)return true;auto* hud=em5::EmergencyGui::getInstanceSafe().tryGetIngameHud();if(!hud)return false;
  auto* bar=hud->getVehicleOrderBar();if(!bar||!bar->getRocketCoreElementDocument())return false;
  doc=bar->getGuiContext().getRocketCoreContext().LoadDocumentFromMemory(R"RML(<rml><head><title>Hannover 080 Alarmierung</title><style>
body {position:absolute;left:34px;top:76px;width:760px;font-family:Delicious;font-size:15px;color:#eeeae2;background-color:#202328;}
#panel {padding:14px;border-top:5px #ca3138;}
.head {font-size:23px;color:#fff4e6;margin-bottom:8px;}
.note {color:#b4b1a9;font-size:13px;margin:6px 0;}
.btn {display:inline-block;padding:8px 11px;background-color:#414347;margin:2px;color:#eeeae2;}
.btn:hover {background-color:#626267;}
.active {background-color:#9c3037;color:#fff4e6;}
.line {display:block;padding:7px;margin:3px 0;background-color:#2d3035;border-left:3px #57595c;}
.selected {background-color:#483237;border-left:3px #f1b3a5;}
.status {display:inline-block;width:36px;color:#eeeae2;background-color:#56575a;text-align:center;padding:4px;}
.ready {background-color:#357550;} .waiting {background-color:#aa743b;} .out {background-color:#375d91;}
.calls {display:inline-block;width:204px;padding-left:9px;} .types {display:inline-block;width:116px;color:#f3e5d6;}
.location {display:inline-block;color:#b9b8b2;width:150px;}
</style></head><body><div id="panel">HANNOVER</div></body></rml>)RML");
  if(!doc)return false;doc->AddEventListener("click",this);doc->Show(0);return true;
 }
 void render(qsf::Map& map,em5::Player& player,const std::vector<const em5::OrderInfo*>& orders){
  auto* panel=doc->GetElementById("panel");if(!panel)return;
  std::string h=button("toggle",expanded?"ALARM ZUKLAPPEN":"ALARM / HANNOVER OEFFNEN",true);
  if(expanded){
   h+="<div class='head'>LEITSTELLE HANNOVER / WACHE 05</div>";
   const char* tabs[]={"Feuerwehr","Rettungsdienst","Polizei","Sonstige"};
   for(unsigned j=0;j<4;++j)h+=button("tab"+std::to_string(j),tabs[j],tab==j);
   h+="<div>"+button("station","Wache 05",!keywords)+button("keywords","Stichworte",keywords)+button("restore","Standardmenue / Notfall")+"</div>";
   if(keywords)h+="<div>"+button("lz","Loeschzug 5")+button("rd","RTW")+button("tech","Technische Hilfe")+"</div>";
   if(tab<2){
    std::set<std::string> types;for(unsigned i=0;i<SLOT_COUNT;++i)if(unsigned(FLEET[i].dept)==tab)types.insert(FLEET[i].type);
    h+="<div>"+button("all","Alle",filter.empty());for(const auto& type:types)h+=button("f"+type,type,filter==type);h+="</div>";
    unsigned count=0;for(unsigned i=0;i<SLOT_COUNT;++i)if(unsigned(FLEET[i].dept)==tab&&(filter.empty()||filter==FLEET[i].type))++count;
    if(page*7>=count)page=0;
    h+="<div class='note'>FRW 5 Roderbruch | "+std::to_string(count)+" Fahrzeuge | Einsatzmittel einzeln waehlen</div>";
    unsigned index=0;
    for(unsigned i=0;i<SLOT_COUNT;++i){
     const auto& f=FLEET[i];auto& s=states[i];if(unsigned(f.dept)!=tab||(!filter.empty()&&filter!=f.type))continue;
     if(index++/7!=page)continue;auto* o=resolve(i,orders);
     bool ready=o&&s.marker&&!s.blocked&&!s.unit&&player.getUnitPool().isUnitAvailableInHQ(*o);
     std::string status=s.unit?"1":int(i)==pending?"C":ready?"2":"6";
     std::string klass=s.unit?" out":int(i)==pending?" waiting":ready?" ready":"";
     h+="<div id='v"+std::to_string(i)+"' class='line"+(s.selected?" selected":"")+"'><span class='status"+klass+"'>"+status+"</span><span class='calls'>"+f.call+"</span><span class='types'>"+f.type+"</span><span class='location'>"+f.place+"</span>"+(s.unit?"Auswaehlen":o?(o->getName()=="TLF"?"Ersatz TLF":"Modell "+o->getName()):"Modell fehlt")+"</div>";
    }
    if(count>7)h+=button("back","Zurueck")+button("next","Weiter")+"  Seite "+std::to_string(page+1);
   }else h+="<div class='note'>Keine Hannoverschen Einsatzmittel fuer diesen Bereich eingerichtet.</div>";
   unsigned selected=0;for(const auto& s:states)if(s.selected)++selected;
   h+="<div class='note'>2 HQ bereit / C Auftrag / 1 Fahrzeug erkannt / 6 nicht verfuegbar. Kein echter FMS-Status.</div>";
   h+="<div>"+button("clear","Auswahl leeren")+button("alarm","ALARMIEREN ("+std::to_string(selected)+")",true)+"</div><div class='note'>"+info+"</div>";
  }
  if(h!=cache){panel->SetInnerRML(h.c_str());cache=h;}
  if(panel->GetElementById("toggle")&&panel->GetOffsetHeight()>0)stock(false);
 }
 void click(qsf::Map& map){
  std::string a;action.swap(a);
  if(a=="toggle")expanded=!expanded;
  else if(a=="restore"){if(pending>=0){info="Bitte laufenden Auftrag abwarten.";return;}for(auto& s:states)if(s.marker){map.destroyEntityById(s.marker);s.marker=0;}stock(true);close();failed=true;queue.clear();return;}
  else if(a=="station"){keywords=false;filter.clear();page=0;}
  else if(a=="keywords"){keywords=true;filter.clear();page=0;}
  else if(a=="all"){filter.clear();page=0;}
  else if(a=="back"&&page>0)--page;
  else if(a=="next")++page;
  else if(a=="clear"){for(auto& s:states)s.selected=false;}
  else if(a=="alarm"&&pending<0&&queue.empty()){for(unsigned i=0;i<SLOT_COUNT;++i)if(states[i].selected){queue.push_back(i);states[i].selected=false;}}
  else if(a=="lz"||a=="rd"||a=="tech"){
   for(auto& s:states)s.selected=false;tab=a=="rd"?1:0;filter.clear();page=0;
   for(unsigned i=0;i<SLOT_COUNT;++i){
    const std::string n=FLEET[i].call;
    if((a=="lz"&&(n.find("05/11-01")!=std::string::npos||n.find("05/48-01")!=std::string::npos||n.find("05/30-01")!=std::string::npos||n.find("05/48-02")!=std::string::npos))||(a=="rd"&&n.find("05/83-01")!=std::string::npos)||(a=="tech"&&n.find("05/53-01")!=std::string::npos))states[i].selected=true;
   }
  }else if(a.size()==4&&a.substr(0,3)=="tab"&&a[3]>='0'&&a[3]<='3'){tab=unsigned(a[3]-'0');page=0;filter.clear();}
  else if(a.size()>1&&a[0]=='f'){filter=a.substr(1);page=0;}
  else if(a.size()>1&&a[0]=='v'&&a.substr(1).find_first_not_of("0123456789")==std::string::npos){
   unsigned i=unsigned(std::strtoul(a.c_str()+1,nullptr,10));if(i>=SLOT_COUNT)return;
   if(states[i].unit&&validUnit(map,states[i].unit))em5::Game::getInstanceSafe().getSelectionManager().setSelectionById(states[i].unit);
   else if(!states[i].blocked&&int(i)!=pending&&!states[i].unit)states[i].selected=!states[i].selected;
  }
 }
 void tick(const qsf::JobArguments& args){
  try{
   qsf::Map& map=QSF_MAINMAP;if(map.getGlobalAssetId()!=2109877558ULL||failed)return;
   auto& g=em5::Game::getInstanceSafe();if(g.getPlayerManager().getAllPlayers().size()!=1)return;
   auto* player=em5::PlayerManager::getLocalPlayer();if(!player)return;
   refresh-=args.getSecondsPassed();if(refresh>0&&action.empty())return;float dt=.15f-refresh;if(dt<0.f)dt=0.f;refresh=.15f;
   if(!makeDoc())return;
   std::vector<const em5::OrderInfo*> orders;player->getUnitPool().getAllUnitOrderInfos(orders);
   std::vector<std::string> names;for(auto* o:orders)if(o)names.push_back(o->getName());
   if(names!=seenOrders){seenOrders=names;for(const auto& n:names)log("ORDER "+n);}
   for(unsigned i=0;i<SLOT_COUNT;++i){
    if(!states[i].marker){if(!marker(map,i,resolve(i,orders)))throw 1;}
    // A vanished vehicle may still have a delayed order or be returning; fail closed.
    if(states[i].unit&&!validUnit(map,states[i].unit)){states[i].unit=0;states[i].blocked=true;}
   }
   click(map);if(failed)return;poll(map,*player,orders,dt);
   if(pending<0&&!queue.empty()){unsigned i=queue.front();queue.pop_front();request(map,*player,i,resolve(i,orders));}
   render(map,*player,orders);
  }catch(...){log("ERROR dispatch disabled; restoring HUD");queue.clear();try{if(pending<0){qsf::Map& map=QSF_MAINMAP;for(auto& s:states)if(s.marker){map.destroyEntityById(s.marker);s.marker=0;}}stock(true);close();}catch(...){}failed=true;}
 }
};
HannoverDispatch* dispatch=nullptr;
bool startDispatch(){if(dispatch)return true;dispatch=new HannoverDispatch();dispatch->init();return true;}
void stopDispatch(){delete dispatch;dispatch=nullptr;}
}
// Keep the Win32 macro available to the rest of Plugin.cpp.
#pragma pop_macro("TRANSPARENT")

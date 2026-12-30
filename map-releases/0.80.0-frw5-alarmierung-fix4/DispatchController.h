#pragma once
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#pragma comment(lib,"user32.lib")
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
#include <qsf/asset/AssetProxy.h>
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
#include "HannoverFontMode.h"
#if HANNOVER_FONT_MEMORY
#include <Rocket/Core/FontDatabase.h>
#include "HannoverFontData.h"
#endif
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
 bool stockConfirmed=false,customFont=false,fontTried=false;
 bool markersChecked=false,treesPlaced=false;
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
  log("dispatch Fix4 registered (static markers, outward orientation, native vegetation)");
 }
 void start(const qsf::MessageParameters&){
  job.unregister();reset();job.registerAt(em5::Jobs::SIMULATION_LOGIC,boost::bind(&HannoverDispatch::tick,this,_1));
 }
 void reset(){ stockConfirmed=false;markersChecked=false;treesPlaced=false; for(unsigned i=0;i<SLOT_COUNT;++i)states[i]=State();pending=-1;queue.clear();prior.clear();seenOrders.clear();expanded=true;keywords=false;failed=false;tab=page=0;filter.clear();info.clear();cache.clear();action.clear();refresh=0; }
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
 // Fixed map yaw points towards the building. Turn 180 degrees about world Y.
 // Use the same absolute quaternion for the entry marker and the order destination.
 static glm::quat rot(unsigned i){const float y=FLEET[i].yaw+3.14159265358979323846f;return glm::quat(std::cos(y*.5f),0.f,std::sin(y*.5f),0.f);}
 static bool matches(const std::string& keys,const std::string& n){return ("|"+keys+"|").find("|"+n+"|")!=std::string::npos;}
 const em5::OrderInfo* resolve(unsigned i,const std::vector<const em5::OrderInfo*>& orders){
  std::string keys=FLEET[i].keys;
  while(!keys.empty()){ auto sep=keys.find('|');const auto key=keys.substr(0,sep);for(const auto* o:orders)if(o&&o->getName()==key&&o->getPrefab().isValid())return o;if(sep==std::string::npos)break;keys.erase(0,sep+1); }
  return nullptr;
 }
 // The marker is an actual map entity with a complete prefab UnitList BEFORE simulation.
 bool marker(qsf::Map& map,unsigned i){
  const Id expected=791200000000000001ULL+i;
  auto* e=map.getEntityById(expected);if(!e){log("MARKER missing "+std::to_string(expected));return false;}
  auto* p=e->getComponent<em5::UnitSpawnPointComponent>();
  auto* tr=e->getComponent<qsf::TransformComponent>();
  if(!p||!tr||!p->isEntry()||p->getUnitList().empty()){log("MARKER invalid "+std::to_string(expected));return false;}
  const auto q=tr->getPosition(),target=pos(i);
  if(glm::length(q-target)>.1f){log("MARKER wrong position "+std::to_string(expected));return false;}
  // Retain the exact marker position; never turn an already spawned vehicle.
  tr->setPositionAndRotation(q,rot(i));
  std::string list;for(const auto& key:p->getUnitList())list+=" "+key;
  states[i].marker=expected;log("MARKER OK "+std::to_string(expected)+" outward=180deg"+list);return true;
 }
 bool supportsMarker(qsf::Map& map,unsigned i,const em5::OrderInfo& order){
  auto* e=map.getEntityById(states[i].marker);if(!e)return false;
  auto* p=e->getComponent<em5::UnitSpawnPointComponent>();if(!p)return false;
  const auto& keys=p->getUnitList();
  return std::find(keys.begin(),keys.end(),order.getName())!=keys.end();
 }
 bool available(unsigned i,em5::Player& player,const std::vector<const em5::OrderInfo*>& orders){
  const auto* o=resolve(i,orders);const auto& s=states[i];
  return o&&s.marker&&!s.blocked&&!s.unit&&int(i)!=pending&&player.getUnitPool().isUnitAvailableInHQ(*o)&&player.getUnitPool().getNumberInHQ(*o)>0;
 }
 void placeNativeTrees(qsf::Map& map){
  if(treesPlaced)return;treesPlaced=true;
  // References to locally installed native decoration prefabs only.
  struct Tree { unsigned id;float x,y,z,scale,yaw; };
  static const Tree trees[]={
   {243755, -1236.801888f, 0.290000f, -537.481563f, 0.594000f, 0.000000f},
   {243766, -1231.315933f, 0.290000f, -525.695372f, 0.490000f, 1.710000f},
   {243756, -1202.617114f, 0.290000f, -477.235307f, 0.667000f, 3.420000f},
   {243760, -1180.508431f, 0.290000f, -487.319757f, 0.573000f, 5.130000f},
   {243767, -1162.311984f, 0.290000f, -495.619716f, 0.646000f, 6.840000f},
   {243761, -1146.142681f, 0.290000f, -503.544589f, 0.708000f, 8.550000f},
   {243755, -1207.160817f, 0.290000f, -552.980174f, 0.531000f, 10.260000f},
   {243768, -1191.693837f, 0.290000f, -560.035138f, 0.615000f, 11.970000f},
   {243760, -1184.415258f, 0.290000f, -563.355122f, 0.552000f, 13.680000f},
  };
  unsigned placed=0;
  for(unsigned i=0;i<sizeof(trees)/sizeof(Tree);++i){
   const auto& t=trees[i];const std::string name="H07912_tree_"+std::to_string(i);
   bool exists=false;for(auto* meta:qsf::ComponentMapQuery(map).getAllInstances<qsf::MetadataComponent>())if(meta&&meta->getName()==name){exists=true;break;}
   if(exists){++placed;continue;}
   const qsf::AssetProxy asset(static_cast<qsf::GlobalAssetId>(t.id));
   if(!asset.isValid()){log("TREE asset absent "+std::to_string(t.id));continue;}
   auto* e=map.createObjectByLocalPrefabAssetId(qsf::StringHash(asset.getLocalAssetId()));
   if(!e){log("TREE prefab spawn failed "+std::to_string(t.id));continue;}
   auto* tr=e->getComponent<qsf::TransformComponent>();auto* m=e->getOrCreateComponent<qsf::MetadataComponent>();
   if(!tr||!m){map.destroyObjectById(e->getId());log("TREE invalid prefab "+std::to_string(t.id));continue;}
   tr->setPositionAndRotation(glm::vec3(t.x,t.y,t.z),glm::quat(std::cos(t.yaw*.5f),0.f,std::sin(t.yaw*.5f),0.f));
   tr->setScale(glm::vec3(t.scale));m->setName(name);++placed;
   log("TREE OK "+name+" "+std::to_string(t.id));
  }
  log("Native vegetation: "+std::to_string(placed)+"/9");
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
  if(!supportsMarker(map,i,*o)){info="Spawnpunkt fehlt oder Fahrzeugtyp nicht zugeordnet.";queue.clear();log(info+" / "+FLEET[i].call);return;}
  auto* entry=em5::UnitSpawnPointComponent::findUnitSpawnPoint(qsf::StringHash(o->getOrderInfoId()),em5::UnitSpawnPointComponent::UNITSPAWNPOINTTYPE_ENTRY,map,pos(i));
  if(!entry||entry->getEntity().getId()!=state.marker){
   info="Engine findet den festen Spawnpunkt nicht. Details im Log.";queue.clear();
   log("SPAWN mismatch "+std::string(FLEET[i].call)+" order="+o->getName()+" expected="+std::to_string(state.marker)+" actual="+(entry?std::to_string(entry->getEntity().getId()):"none"));return;}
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
 const char* fontFamily() const { return customFont?"HannoverUI":"Delicious"; }
 bool loadFont(){
  if(fontTried)return customFont;fontTried=true;
#if HANNOVER_FONT_MEMORY == 2
  customFont=Rocket::Core::FontDatabase::LoadFontFace(Rocket::Core::FontDatabase::FreeType,HANNOVER_UI_FONT,int(sizeof(HANNOVER_UI_FONT)),"HannoverUI",Rocket::Core::Font::STYLE_NORMAL,Rocket::Core::Font::WEIGHT_NORMAL);
#elif HANNOVER_FONT_MEMORY == 1
  customFont=Rocket::Core::FontDatabase::LoadFontFace(HANNOVER_UI_FONT,int(sizeof(HANNOVER_UI_FONT)),"HannoverUI",Rocket::Core::Font::STYLE_NORMAL,Rocket::Core::Font::WEIGHT_NORMAL);
#endif
  log(customFont?"FONT HannoverUI registered":"FONT Delicious fallback; original menu remains until click confirmation");
  return customFont;
 }
 std::string escape(const std::string& str){
  std::string o;
  for(char c:str){if(c=='&')o+="&amp;";else if(c=='<')o+="&lt;";else if(c=='>')o+="&gt;";else if(c=='\'')o+="&apos;";else if(c=='"')o+="&quot;";else o+=c;}return o;
 }
 std::string area(const std::string& id,const std::string& label,int x,int y,int w,int h,const char* bg,const char* fg,int size=15,const char* align="left"){
  // RCSS compatibility: only explicit absolute geometry, no inline-block, spans,
  // inheritance assumptions, flexbox, or CSS shorthand borders.
  return "<div id='"+escape(id)+"' style='position:absolute;left:"+std::to_string(x)+"px;top:"+std::to_string(y)+"px;width:"+std::to_string(w)+"px;height:"+std::to_string(h)+"px;line-height:"+std::to_string(h)+"px;font-family:"+fontFamily()+";font-size:"+std::to_string(size)+"px;font-weight:normal;color:"+fg+";background-color:"+bg+";text-align:"+align+";'>"+escape(label)+"</div>";
 }
 std::string btn(const std::string& id,const std::string& label,int x,int y,int w,bool on=false){
  return area(id,label,x,y,w,30,on?"#a22c33":"#3f4348","#ffffff",14,"center");
 }
 bool makeDoc(){
  if(doc)return true;auto* hud=em5::EmergencyGui::getInstanceSafe().tryGetIngameHud();if(!hud)return false;
  auto* bar=hud->getVehicleOrderBar();if(!bar||!bar->getRocketCoreElementDocument())return false;
  loadFont();
  std::string rml="<rml><head><title>Hannover Alarmierung 080 Fix4</title><style>body {position:absolute;left:34px;top:76px;width:740px;height:560px;background-color:#202328;font-family:"+std::string(fontFamily())+";font-size:15px;color:#ffffff;} #panel {position:absolute;left:0px;top:0px;width:740px;height:560px;}</style></head><body><div id='panel'></div></body></rml>";
  doc=bar->getGuiContext().getRocketCoreContext().LoadDocumentFromMemory(rml.c_str());
  if(!doc)return false;
  doc->SetProperty("font-family",fontFamily());doc->AddEventListener("click",this);doc->Show(0);log("RML document created (fixed geometry)");
  return true;
 }
 void render(qsf::Map& map,em5::Player& player,const std::vector<const em5::OrderInfo*>& orders){
  auto* panel=doc->GetElementById("panel");if(!panel)return;
  std::string h=area("header-bg","",0,0,740,42,"#a22c33","#ffffff")+area("heading","ALARM HANNOVER / WACHE 05",12,0,425,42,"#a22c33","#ffffff",19);
  h+=btn("toggle",expanded?"Einklappen":"Oeffnen",482,6,118);
  h+=btn("restore","Notfall / F7",607,6,125);
  int height=42;
  if(expanded){
   const char* tabs[]={"Feuerwehr","Rettungsdienst","Polizei","Sonstige"};
   for(unsigned j=0;j<4;++j)h+=btn("tab"+std::to_string(j),tabs[j],12+j*179,51,169,tab==j);
   h+=btn("station","Wache 05",12,88,134,!keywords)+btn("keywords","Stichworte",153,88,135,keywords)+btn("activate",stockHidden?"Menue aktiv":"Neues Menue aktivieren",296,88,230,stockHidden);
   int top=124;
   if(keywords){h+=btn("lz","Loeschzug 5",12,top,160)+btn("rd","RTW",179,top,105)+btn("tech","Technische Hilfe",291,top,173);top+=37;}
   if(tab<2){
    std::set<std::string> types;for(unsigned i=0;i<SLOT_COUNT;++i)if(unsigned(FLEET[i].dept)==tab)types.insert(FLEET[i].type);
    int xx=12,yy=top;
    h+=btn("all","Alle",xx,yy,74,filter.empty());xx+=80;
    for(const auto& type:types){
     int w=(std::max)(72,int(type.size())*8+23);if(xx+w>728){xx=12;yy+=34;}
     h+=btn("f"+type,type,xx,yy,w,filter==type);xx+=w+5;
    }
    top=yy+37;unsigned count=0;for(unsigned i=0;i<SLOT_COUNT;++i)if(unsigned(FLEET[i].dept)==tab&&(filter.empty()||filter==FLEET[i].type))++count;
    if(page*7>=count)page=0;
    h+=area("count","FRW 5 Roderbruch / "+std::to_string(count)+" Fahrzeuge",12,top,710,23,"#202328","#e3e3df",14);top+=25;
    unsigned index=0,display=0;
    for(unsigned i=0;i<SLOT_COUNT;++i){
     const auto& f=FLEET[i];auto& s=states[i];if(unsigned(f.dept)!=tab||(!filter.empty()&&filter!=f.type))continue;
     if(index++/7!=page)continue;auto* o=resolve(i,orders);
     bool ready=available(i,player,orders);
     std::string status=s.unit?"1":int(i)==pending?"C":ready?"2":"6";
     const char* col=s.unit?"#375d91":int(i)==pending?"#aa743b":ready?"#357550":"#56575a";
     const char* bg=s.selected?"#713239":"#30343a";std::string key="v"+std::to_string(i);
     int y=top+display*34;display++;
     h+=area(key,"",12,y,716,31,bg,"#ffffff");
     // Unique suffixes preserve XML ID uniqueness; click() resolves the slot.
     h+=area(key+"-status",status,16,y+2,37,27,col,"#ffffff",15,"center");
     h+=area(key+"-call",f.call,61,y,228,31,bg,"#ffffff",15);
     h+=area(key+"-type",f.type,293,y,116,31,bg,"#f0ebdc",15);
     h+=area(key+"-place",f.place,413,y,161,31,bg,"#d4d4d0",13);
     h+=area(key+"-model",s.unit?"Auswaehlen":o?(o->getName()==std::string(f.keys).substr(0,std::string(f.keys).find('|'))?"Modell "+o->getName():"Ersatz "+o->getName()):"Modell fehlt",578,y,147,31,bg,"#ffffff",13);
    }
    top+=int(display)*34+5;
    if(count>7){h+=btn("back","Zurueck",12,top,95)+btn("next","Weiter",114,top,95)+area("page","Seite "+std::to_string(page+1),220,top,200,30,"#202328","#e3e3df");top+=37;}
   }else{h+=area("empty","Keine Einsatzmittel eingerichtet.",12,top,716,32,"#202328","#eeeeee");top+=38;}
   unsigned selected=0;for(const auto& s:states)if(s.selected)++selected;
   h+=area("legend","2 HQ bereit   C Auftrag   1 Fahrzeug erkannt   6 nicht verfuegbar",12,top,716,26,"#202328","#e3e3df",13);
   top+=30;h+=btn("clear","Auswahl leeren",12,top,146)+btn("alarm","ALARMIEREN ("+std::to_string(selected)+")",494,top,234,true);top+=36;
   h+=area("info",info.empty()?"Fahrzeuge einzeln auswaehlen.":info,12,top,716,24,"#202328","#ffffff",13);
   height=top+32;
  }
  std::string hs=std::to_string(height)+"px";
  panel->SetProperty("height",hs.c_str());doc->SetProperty("height",hs.c_str());
  if(h!=cache){panel->SetInnerRML(h.c_str());cache=h;}
  // Never suppress the stock UI on mere background rendering. Only a
  // deliberate click on "Neues Menue aktivieren" can hide the existing UI.
  if(stockConfirmed&&panel->GetElementById("toggle")&&panel->GetOffsetHeight()>0)stock(false);
 }
 void click(qsf::Map& map,em5::Player& player,const std::vector<const em5::OrderInfo*>& orders){
  std::string a;action.swap(a);
  if(a.size()>1&&a[0]=='v'){auto dash=a.find('-');if(dash!=std::string::npos)a.resize(dash);}
  if(a=="toggle")expanded=!expanded;
  else if(a=="activate"){stockConfirmed=true;info="Neues Alarmierungsmenue aktiv. F7 stellt Standardmenue wieder her.";log(info);}
  else if(a=="restore"){if(pending>=0){info="Bitte laufenden Auftrag abwarten.";return;}stock(true);close();failed=true;queue.clear();return;}
  else if(a=="station"){keywords=false;filter.clear();page=0;}
  else if(a=="keywords"){keywords=true;filter.clear();page=0;}
  else if(a=="all"){filter.clear();page=0;}
  else if(a=="back"&&page>0)--page;
  else if(a=="next")++page;
  else if(a=="clear"){for(auto& s:states)s.selected=false;}
  else if(a=="alarm"&&pending<0&&queue.empty()){for(unsigned i=0;i<SLOT_COUNT;++i)if(states[i].selected){if(available(i,player,orders))queue.push_back(i);states[i].selected=false;}}
  else if(a=="lz"||a=="rd"||a=="tech"){
   for(auto& s:states)s.selected=false;tab=a=="rd"?1:0;filter.clear();page=0;
   for(unsigned i=0;i<SLOT_COUNT;++i){
    const std::string n=FLEET[i].call;
    if((a=="lz"&&(n.find("05/11-01")!=std::string::npos||n.find("05/48-01")!=std::string::npos||n.find("05/30-01")!=std::string::npos||n.find("05/48-02")!=std::string::npos))||(a=="rd"&&n.find("05/83-01")!=std::string::npos)||(a=="tech"&&n.find("05/53-01")!=std::string::npos))states[i].selected=available(i,player,orders);
   }
  }else if(a.size()==4&&a.substr(0,3)=="tab"&&a[3]>='0'&&a[3]<='3'){tab=unsigned(a[3]-'0');page=0;filter.clear();}
  else if(a.size()>1&&a[0]=='f'){filter=a.substr(1);page=0;}
  else if(a.size()>1&&a[0]=='v'&&a.substr(1).find_first_not_of("0123456789")==std::string::npos){
   unsigned i=unsigned(std::strtoul(a.c_str()+1,nullptr,10));if(i>=SLOT_COUNT)return;
   if(states[i].unit&&validUnit(map,states[i].unit))em5::Game::getInstanceSafe().getSelectionManager().setSelectionById(states[i].unit);
   else if(available(i,player,orders))states[i].selected=!states[i].selected;
   else {states[i].selected=false; info="Nicht alarmierbar: Modell, HQ oder Spawnpunkt fehlt."; }
  }
 }
 void tick(const qsf::JobArguments& args){
  try{
   qsf::Map& map=QSF_MAINMAP;if(map.getGlobalAssetId()!=2109877558ULL||failed)return;
   try {placeNativeTrees(map);} catch(...) {log("TREE exception; alarm menu remains independent");treesPlaced=true;}
   DWORD foregroundPid=0;GetWindowThreadProcessId(GetForegroundWindow(),&foregroundPid);
   if(foregroundPid==GetCurrentProcessId()&&(GetAsyncKeyState(VK_F7)&1)){action="restore";}
   auto& g=em5::Game::getInstanceSafe();if(g.getPlayerManager().getAllPlayers().size()!=1)return;
   auto* player=em5::PlayerManager::getLocalPlayer();if(!player)return;
   refresh-=args.getSecondsPassed();if(refresh>0&&action.empty())return;float dt=.15f-refresh;if(dt<0.f)dt=0.f;refresh=.15f;
   if(!makeDoc())return;
   std::vector<const em5::OrderInfo*> orders;player->getUnitPool().getAllUnitOrderInfos(orders);
   std::vector<std::string> names;for(auto* o:orders)if(o)names.push_back(o->getName());
   if(names!=seenOrders){seenOrders=names;for(const auto& n:names)log("ORDER "+n);}
   if(!markersChecked){markersChecked=true;for(unsigned i=0;i<SLOT_COUNT;++i)if(!marker(map,i))states[i].blocked=true;}
   for(unsigned i=0;i<SLOT_COUNT;++i){
    if(states[i].selected&&!available(i,*player,orders))states[i].selected=false;
    // A vanished vehicle may still have a delayed order or be returning; fail closed.
    if(states[i].unit&&!validUnit(map,states[i].unit)){states[i].unit=0;states[i].blocked=true;}
   }
   click(map,*player,orders);if(failed)return;poll(map,*player,orders,dt);
   if(pending<0&&!queue.empty()){unsigned i=queue.front();queue.pop_front();request(map,*player,i,resolve(i,orders));}
   render(map,*player,orders);
  }catch(...){log("ERROR dispatch disabled; restoring HUD");queue.clear();try{stock(true);close();}catch(...){}failed=true;}
 }
};
HannoverDispatch* dispatch=nullptr;
bool startDispatch(){if(dispatch)return true;dispatch=new HannoverDispatch();dispatch->init();return true;}
void stopDispatch(){delete dispatch;dispatch=nullptr;}
}
// Keep the Win32 macro available to the rest of Plugin.cpp.
#pragma pop_macro("TRANSPARENT")

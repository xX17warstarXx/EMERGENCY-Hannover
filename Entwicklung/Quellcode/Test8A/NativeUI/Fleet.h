#pragma once
#undef TRANSPARENT
#pragma warning(push)
#pragma warning(disable: 4244 4267 4251 4275 4800 4996)
#include <em5/gui/hud/vehicle/VehicleOrderBar.h>
#include <qsf/gui/GuiContext.h>
#include <Rocket/Core/Context.h>
#include <Rocket/Core/Event.h>
#include <Rocket/Core/EventListener.h>
#pragma warning(pop)
#include <vector>
#include <set>
#include <algorithm>
#include <cstdlib>
#include "Station78.h"
#include <em5/action/base/SpawnUnitAction.h>
#include <em5/game/units/OrderInfoManager.h>
#include <em5/game/player/PlayerManager.h>
#include <em5/map/MapHelper.h>
#include <qsf/asset/AssetProxy.h>
#include <em5/game/GameSimulation.h>
#include <em5/game/units/UnitPoolManager.h>
// The freeplay SDK declares an enum member named ERROR.
#ifdef ERROR
#undef ERROR
#endif
#include <em5/freeplay/FreeplaySystem.h>
#ifdef ERROR
#undef ERROR
#endif
#include <em5/freeplay/pool/FreeplayEventPoolManager.h>
#include <em5/EM5Helper.h>
#include "StartupGuard.h"
#include "MapAudit8.h"
#include <exception>
struct Fleet52: Rocket::Core::EventListener {
    typedef unsigned long long Id;
    typedef std::chrono::steady_clock Clock;
    struct Row {Id id; int group; std::string type,org,name,uid; bool rtw;};
    struct Ask {std::string ticket,uid;Clock::time_point end;};
    struct Reply {std::string ticket,state;};
    std::vector<Row> rows;
    std::map<Id,Ask> open;
    std::map<Id,Reply> receipts;
    std::map<std::string,glm::vec3> sites;
    Rocket::Core::ElementDocument* doc=nullptr;
    std::string click,cache,info,organization;
    Station78 station;
    Id prototypeId=0;
    bool attempted=false;
    std::string debugState;
    void debug(const std::string& state){if(debugState!=state){debugState=state;runtime47("UI "+state);}}
    static bool isHannover(qsf::Map& map){
        return map.getGlobalAssetId()==2109877558ULL;
    }
    bool preflight(qsf::Map& map,const StartupGuard77& startup){
        try {
        if(!isHannover(map)){info="Test nur auf Hannover";return false;}
        const auto health=startup.snapshot();
        if(!health.ready()){info="Gesperrt: "+health.reason();return false;}
        if(!MapAudit8::worldsReady(map)){info="Gesperrt: Weltmodelle 0 / 1 fehlen";return false;}
        auto* game=em5::Game::getInstance();
        if(!game || !em5::Plugin::instance() || !em5::PlayerManager::getLocalPlayer()){
            info="Spiel / Spieler nicht bereit";return false;
        }
        const auto& events=EM5_FREEPLAY.getEventPoolManager().getEventPoolMap();
        const auto ep=events.find("hannover_freeplay_eventpool");
        const auto* up=game->getSimulation().getUnitPoolManager().getUnitPoolDefinitionById(
            qsf::StringHash("hannover_freeplay_unitpool"));
        const bool eventReady=ep!=events.end() && !ep->second.getEventDefinitions().empty();
        const bool unitReady=up && !up->mUnits.empty();
        runtime47("PREFLIGHT eventpool="+std::to_string(eventReady)+" unitpool="+std::to_string(unitReady));
        if(!eventReady || !unitReady){info="Gesperrt: Hannover-Pools fehlen oder sind leer";return false;}
        // Both log startup and real registered world IDs are now required;
        // their presence still does not guarantee a connected road network.
        if(!startup.snapshot().ready()){info="Gesperrt: Spielstart / Navigation";return false;}
        return true;
        } catch(const std::exception& e){runtime47(std::string("PREFLIGHT exception: ")+e.what());}
          catch(...){runtime47("PREFLIGHT exception");}
        info="Gesperrt: Vorpruefung fehlgeschlagen";return false;
    }
    void spawnPrototype(qsf::Map& map,const StartupGuard77& startup){
        runtime47("SPAWN requested");
        if(attempted){info="Test bereits versucht; Karte neu laden";return;}
        std::string phase="preflight";
        Id created=0;
        bool setupStarted=false;
        try {
            if(!preflight(map,startup)){runtime47("SPAWN blocked: "+info);return;}
            auto* player=em5::PlayerManager::getLocalPlayer();
            if(!player){info="Kein lokaler Spieler";return;}
            phase="orderinfo";
            const auto& manager=em5::Game::getInstanceSafe().getOrderInfoManager();
            const em5::OrderInfo* order=nullptr;
            unsigned candidates=0;
            auto valid=[](const em5::OrderInfo* o){
                return o && o->hasUnitTag(em5::CommandableComponent::UNITTAG_FIREFIGHTERS_TLF) && o->getPrefab().isValid();
            };
            runtime47("ORDERINFO registry count="+std::to_string(manager.getElements().size()));
            for(const auto& entry:manager.getElements()){
                if(valid(entry.second)){
                    runtime47("ORDERINFO TLF candidate key="+std::to_string(entry.first));
                    order=entry.second;++candidates;
                }
            }
            if(candidates!=1 || !order){info="TLF OrderInfo fehlt oder ist mehrdeutig";return;}
            const auto& prefab=order->getPrefab();
            const auto localId=prefab.getLocalAssetId();
            const std::string localName=prefab.getLocalAssetName();
            // LocalAssetId is uint32, NOT a string or C-string pointer.
            runtime47("ORDERINFO selected prefab="+std::to_string(localId)+" name="+localName);
            if(!prefab.isValid() || !prefab.getCachedAsset() || localName.empty() ||
                localName.find("/prefab/")==std::string::npos){
                info="TLF-Prefab nicht eindeutig aufloesbar";return;
            }
            if(!startup.snapshot().ready()){info="Gesperrt: Spielstart / Navigation";return;}
            attempted=true; // No repeated native creation in the same session.
            phase="create";
            runtime47("SPAWN stage create begin");
            auto* entity=em5::MapHelper(map).createObjectByLocalPrefabAssetId(qsf::StringHash(localId));
            if(!entity){info="Prefab konnte nicht erzeugt werden";return;}
            created=entity->getId();
            runtime47("SPAWN stage create complete entity="+std::to_string(created));
            phase="components";
            auto* transform=entity->getComponent<qsf::TransformComponent>();
            if(!transform || !entity->getComponent<em5::RoadVehicleComponent>() ||
                !entity->getComponent<em5::CommandableComponent>() ||
                !entity->getComponent<qsf::ActionComponent>() || !startup.snapshot().ready()){
                if(!map.destroyEntityById(created)) {prototypeId=created;info="Testobjekt konnte nicht entfernt werden; Karte neu laden";}
                else info="Prefab-Komponenten / Navigation ungueltig";
                created=0;return;
            }
            phase="position";
            transform->setPosition(Station78::node(0,0.30f));
            phase="setup";
            setupStarted=true;
            runtime47("SPAWN stage setup begin");
            em5::SpawnUnitAction::setupCreatedEntityAsUnitVehicle(*entity,*order,*player);
            runtime47("SPAWN stage setup complete");
            phase="verify";
            entity=map.getEntityById(created);
            transform=entity?entity->getComponent<qsf::TransformComponent>():nullptr;
            if(!entity || !transform || !startup.snapshot().ready() || !Station78::isFireVehicle(*entity)){
                prototypeId=entity?created:0;
                info="TLF nicht als Spielerfahrzeug bestaetigt; Karte neu laden";
                return;
            }
            transform->setPosition(Station78::node(0,0.30f));
            prototypeId=created;station.staged=created;
            info="TLF erzeugt: Steuerbarkeit testen";
            runtime47("SPAWN stage verified entity="+std::to_string(created));
        } catch(const std::exception& e){
            info="TLF-Test abgebrochen ("+phase+"); Karte neu laden";
            runtime47("SPAWN C++ exception phase="+phase+" detail="+e.what());
        } catch(...){
            info="TLF-Test abgebrochen ("+phase+"); Karte neu laden";
            runtime47("SPAWN C++ exception phase="+phase);
        }
        // Do not destroy a partly registered player unit: setup may already
        // have inserted it into the player's unit pool. Reload is safer.
        if(created && !prototypeId){
            prototypeId=created;
            if(!setupStarted){
                try {if(map.getEntityById(created) && map.destroyEntityById(created))prototypeId=0;}
                catch(...){runtime47("SPAWN cleanup failed; reload map");}
            }
        }
    }
    Clock::time_point next{};
    bool expanded=true,setup=false;
    int tab=0,page=0;
    void ProcessEvent(Rocket::Core::Event& ev) override {
        for(auto* e=ev.GetTargetElement();e && e!=doc;e=e->GetParentNode()){
            std::string id=e->GetId().CString();
            if(!id.empty() && id!="board" && id!="content"){
                if(id=="toggle" || expanded){click=id;ev.StopPropagation();}
                return;
            }
        }
    }
    void close(){
        if(doc){
            doc->RemoveEventListener("click",this);
            doc->Close();doc->RemoveReference();doc=nullptr;
        }
        open.clear();sites.clear();receipts.clear();rows.clear();station.clear();prototypeId=0;attempted=false;
        cache.clear();info.clear();click.clear();organization.clear();setup=false;page=0;expanded=true;
    }
    static std::string text(const std::string& raw){
        std::string out;
        for(char c:raw) if(c>=32 && c<127 && c!='<' && c!='>' && c!='&') out+=c;
        return out;
    }
    void record(qsf::Entity& e,em5::CommandableComponent& u,const Names50& n){
        const auto key=std::to_string(e.getId());
        const bool rtw=u.isAmbulanceRTW();
        int group=u.hasUnitTag(em5::CommandableComponent::UNITTAG_DEPARTMENT_FIREFIGHTERS)?0:
            (rtw||u.isAmbulanceNEF()||u.hasUnitTag(em5::CommandableComponent::UNITTAG_DEPARTMENT_AMBULANCE))?1:
            u.hasUnitTag(em5::CommandableComponent::UNITTAG_DEPARTMENT_POLICE)?2:3;
        auto get=[&key](const std::map<std::string,std::string>& m)->std::string{
            auto it=m.find(key);return it==m.end()?"":it->second;
        };
        std::string type=rtw?"RTW":u.isAmbulanceNEF()?"NEF":u.getUnitTagsAsString();
        auto space=type.find_last_of(" ");
        if(space!=std::string::npos)type=type.substr(space+1);
        rows.push_back(Row{e.getId(),group,text(type),text(get(n.org)),text(get(n.labels)),get(n.uid),rtw});
        auto it=open.find(e.getId());
        if(it!=open.end() && (!rtw || it->second.uid!=rows.back().uid || Clock::now()>it->second.end))open.erase(it);
    }
    void prune(){
        std::set<Id> valid;
        for(const auto& row:rows)valid.insert(row.id);
        for(auto it=open.begin();it!=open.end();)if(!valid.count(it->first))it=open.erase(it);else ++it;
        for(auto it=receipts.begin();it!=receipts.end();)if(!valid.count(it->first))it=receipts.erase(it);else ++it;
    }
    bool authorize(Id id,const Drive49& d,glm::vec3& point){
        auto it=open.find(id);
        if(it==open.end() || it->second.ticket!=d.token || it->second.uid!=d.uid || Clock::now()>it->second.end || !sites.count(d.hospital))return false;
        point=sites.at(d.hospital);
        open.erase(it);
        return true;
    }
    static std::string button(const std::string& id,const std::string& label,bool active=false){
        const std::string kind=id=="toggle"?"header":id.compare(0,3,"tab")==0?"tab":"chip";
        return "<div id='"+id+"' class='"+kind+(active?" on":"")+"'>"+label+"</div>";
    }
    void update(qsf::Map& map,const StartupGuard77& startup){
        if(Clock::now()<next && click.empty())return;
        next=Clock::now()+std::chrono::milliseconds(125);
        auto* hud=em5::EmergencyGui::getInstanceSafe().tryGetIngameHud();
        if(!hud){debug("HUD missing");return;}
        auto* bar=hud->getVehicleOrderBar();
        if(!bar){debug("VehicleOrderBar missing");return;}
        
        if(!doc){
            debug("HUD and VehicleOrderBar found; loading RML");
            doc=bar->getGuiContext().getRocketCoreContext().LoadDocumentFromMemory(R"GUI(<rml><head><title>Fahrzeugauswahl</title><style>
body { position:absolute; left:22px; top:105px; width:340px; height:auto; margin:0px; padding:0px; background-color:transparent; font-charset: U+0020-00FF,U+0400-04FF, U+0102-017C; font-family: "RobotoRegular"; font-weight: normal; font-style: normal; font-size:16px; color:#e7f2ff; }
#board { display:block; width:340px; height:auto; margin:0px; padding:0px; background-color:transparent; }
.header { display:block; width:320px; height:32px; line-height:32px; padding:0px 10px; background-color:#204d60; color:#ffffff; }
#content { display:block; width:324px; height:auto; max-height:380px; overflow-y:auto; padding:6px 8px; background-color:#101827; }
.note { display:block; color:#98b3cb; margin:4px 0px; font-size:13px; }
.tab { display:inline-block; width:134px; height:30px; line-height:30px; padding:0px 6px; margin:2px; background-color:#1f334a; color:#eaf5ff; }
.chip { display:block; min-height:24px; padding:4px 6px; margin:3px 0px; background-color:#1f334a; color:#eaf5ff; }
.row { display:block; min-height:24px; padding:5px; margin:3px 0px; background-color:#182a3c; }
.header:hover,.tab:hover,.chip:hover,.row:hover { background-color:#285c80; }
.on { background-color:#204d60; color:#ffffff; }
</style></head><body><div id="board">Fahrzeugauswahl</div></body></rml>)GUI");
            if(!doc){debug("RML load failed");return;}
            doc->AddEventListener("click",this);
            doc->Show(0);
            debug("RML document shown");
        }
        auto* board=doc->GetElementById("board");
        if(!board){debug("board missing");return;}
        debug("board ready");
        auto& selection=em5::Game::getInstanceSafe().getSelectionManager();
        Id selected=selection.getSelectionSize()==1?selection.getSelectedId():0;
        std::string action;action.swap(click);
        if(!action.empty())runtime47("CLICK "+action);
        if(action=="spawn71" && expanded && tab==0){spawnPrototype(map,startup);runtime47("SPAWN result: "+info);}
        if(action=="toggle") expanded=!expanded;
        const char* tabs[]={"Feuerwehr","Rettungsdienst","Polizei","Technische Hilfe"};
        for(int i=0;i<4;i++)if(action=="tab"+std::to_string(i)){tab=i;organization.clear();page=0;setup=false;info.clear();}
        if(action=="order" && preflight(map,startup)){
            expanded=false;
            if(tab==0)bar->clickFireDepartment();
            if(tab==1)bar->clickAmbulanceDepartment();
            if(tab==2)bar->clickPoliceDepartment();
            if(tab==3)bar->clickTechDepartment();
        }
        // The click handler only records a request. Map entities are changed by
        // Scanner47 on the game simulation thread after validation.
        if(action.compare(0,5,"park-")==0 && preflight(map,startup)){
            const std::string n=action.substr(5);
            if(!n.empty()&&n.find_first_not_of("0123456789")==std::string::npos){
                station.requestStage(static_cast<Id>(std::strtoull(n.c_str(),nullptr,10)));
            }
        }
        if(action.compare(0,5,"alarm")==0 && preflight(map,startup)){
            const std::string n=action.substr(5);
            if(!n.empty()&&n.find_first_not_of("0123456789")==std::string::npos){
                station.requestDepart(static_cast<Id>(std::strtoull(n.c_str(),nullptr,10)));
            }
        }
        if(action=="setup")setup=!setup;
        if(action.compare(0,4,"org-")==0){organization=action.substr(4);page=0;}
        if(action=="back" && page>0)--page;
        if(action=="more")++page;
        std::string html=button("toggle",expanded?"Fahrzeugauswahl -":"Fahrzeugauswahl +",true);
        if(expanded){
            html+="<div id='content'>";
            for(int i=0;i<4;i++)html+=button("tab"+std::to_string(i),tabs[i],i==tab);
            std::set<std::string> orgs;
            for(const auto& r:rows)if(r.group==tab&&!r.org.empty())orgs.insert(r.org);
            if(!orgs.count(organization))organization.clear();
            if(!orgs.empty()){
                html+="<div>"+button("org-","Alle",organization.empty());
                for(const auto& o:orgs)html+=button("org-"+o,o,organization==o);
                html+="</div>";
            }
            int total=0;
            for(const auto& r:rows)if(r.group==tab&&(organization.empty()||r.org==organization))++total;
            if(page*5>=total)page=0;
            int index=0;
            const Row* chosen=nullptr;
            for(const auto& r:rows){
                if(r.group!=tab||(!organization.empty()&&r.org!=organization))continue;
                const auto key=std::to_string(r.id);
                if(action=="v"+key){
                    auto* e=map.getEntityById(r.id);
                    if(e && em5::EntityHelper(*e).isUnitFromLocalPlayer()){
                        selection.setSelectionById(r.id);selected=r.id;info.clear();setup=false;
                    }
                }
                if(r.id==selected)chosen=&r;
                if(index++/5!=page)continue;
                html+="<div id='v"+key+"' class='row"+(selected==r.id?" on":"")+"'>"+r.type+"   /   "+(r.name.empty()?"Objekt "+key:r.name)+"   "+r.org+"   #"+key+"</div>";
            }
            if(!total)html+="<div class='note'>Keine Fahrzeuge dieser Kategorie auf der Karte</div>";
            if(tab==0){
                html+="<div>"+button("spawn71","TLF TEST ERZEUGEN",true)+"</div>";
                const auto health=startup.snapshot();
                if(!info.empty())html+="<div class='note'>"+text(info)+"</div>";
                else if(!health.ready())html+="<div class='note'>Gesperrt: "+health.reason()+"</div>";
                html+="<div class='note'>FRW 5 / Testalarmierung</div>";
                html+="<div class='note'>1. Fahrzeug anfordern (Spielmenue)  2. Fahrzeug markieren  3. Bereitstellen  4. Alarmieren</div>";
                if(chosen && chosen->group==0){
                    const auto key=std::to_string(chosen->id);
                    html+="<div>"+button("park-"+key,"AN WACHE 5 BEREITSTELLEN (TEST)") +"</div>";
                    html+="<div>"+button("alarm"+key,"ALARMIEREN / ZUM VORPLATZ FAHREN",true)+"</div>";
                }
                html+="<div class='note'>"+(startup.snapshot().ready()?station.message:std::string("Wache 5: nicht bestaetigt"))+"</div>";
                html+="<div class='note'>Testfahrt ohne Kollisions- und Strassenrouting. Nur vorhandene Spieler-Fahrzeuge.</div>";
                html+="<div class='note'>05/11-01 ELW | 05/38-01 GW-Hoehe | 05/48-01 HLF | 05/59-02 GW-Service</div>";
            }
            if(tab==1){html+="<div class='note'>FRW 5 / Rettungsdienst (Referenz)</div>";
                html+="<div class='note'>05/83-01 RTW | 05/83-09 Reserve | 05/87-02 Reserve ITW</div>";}
            if(total>5)html+=button("back","Zurueck")+button("more","Weiter");
            html+="<div>"+button("order",tab==0?"FEUERWEHRFAHRZEUG ANFORDERN":"Einsatzmittel nachfordern")+"</div>";
            if(chosen && chosen->rtw){
                const Id id=chosen->id;
                auto* e=map.getEntityById(id);
                const std::string key=std::to_string(id);
                auto* tr=e?e->getComponent<qsf::TransformComponent>():nullptr;
                if(action=="ask"+key && tr && !chosen->uid.empty() && !sites.empty()){
                    open[id]=Ask{std::to_string(Clock::now().time_since_epoch().count()),chosen->uid,Clock::now()+std::chrono::seconds(180)};
                    info="Sprechwunsch aktiv / Status 4 erforderlich";
                }
                if(action=="cancel"+key){open.erase(id);info="Sprechwunsch beendet";}
                html+="<div class='note'>RTW   /   "+(chosen->name.empty()?key:chosen->name)+"</div>";
                if(open.count(id))html+=button("cancel"+key,"Sprechwunsch abbrechen",true);
                else if(!chosen->uid.empty() && !sites.empty())html+=button("ask"+key,"Sprechwunsch Klinik",true);
                else html+="<div class='note'>RTW zuordnen und Klinikpunkt setzen</div>";
                if(open.empty())html+=button("setup","Klinikpunkte",setup);
                if(setup && open.empty()){
                    html+="<div class='note'>Aktuelle RTW-Position als Zufahrt speichern</div>";
                    for(const std::string h:{"MHH-ZNA","MHH-KIND","NORD","SILO","AUF"}){
                        if(action=="site"+key+h && tr){sites[h]=tr->getPosition();info=h+" gespeichert";}
                        html+=button("site"+key+h,h,sites.count(h)>0);
                    }
                }
            }
            if(tab!=0 && !info.empty())html+="<div class='note'>"+text(info)+"</div>";
            html+="</div>";
        }
        if(html!=cache){
            board->SetInnerRML(html.c_str());
            // Both the document and its only container shrink. No hidden
            // panel, fixed-height body, padding, or invisible hit region.
            doc->SetProperty("height",expanded?"auto":"32px");
            board->SetProperty("height",expanded?"auto":"32px");
            cache=html;
            runtime47(std::string("UI layout width=340 height=")+(expanded?"auto":"32")+" children="+std::to_string(board->GetNumChildren()));
        }

        // Original alarm bar stays available during prototype testing.
    }
};

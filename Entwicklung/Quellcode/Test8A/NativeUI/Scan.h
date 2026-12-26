#include <windows.h>
// WinGDI defines ERROR as a numeric macro; shield SDK enums and their uses.
#pragma push_macro("ERROR")
#ifdef ERROR
#undef ERROR
#endif
#ifdef TRANSPARENT
#undef TRANSPARENT
#endif
#include <qsf/math/Color4.h>
#include <em5/plugin/Jobs.h>
#include <em5/plugin/Messages.h>
#include <em5/map/EntityHelper.h>
#include <em5/command/component/CommandableComponent.h>
#include <qsf/job/JobProxy.h>
#include <qsf/job/JobArguments.h>
#include <qsf/message/MessageProxy.h>
#include <qsf/message/MessageConfiguration.h>
#include <qsf/map/Entity.h>
#include <qsf/map/Map.h>
#include <qsf/map/query/ComponentMapQuery.h>
#include <qsf/component/base/TransformComponent.h>
#include <qsf/asset/AssetProxy.h>
#include <qsf/QsfHelper.h>
#include <boost/bind.hpp>
#include <sstream>
#include <chrono>
#include <locale>
#include "Drive.h"
#include <em5/action/ActionPriority.h>
#include <em5/action/move/MoveAction.h>
#include <em5/component/vehicle/RoadVehicleComponent.h>
#include <qsf/logic/action/ActionComponent.h>
#include <qsf_ai/navigation/goal/ReachSinglePointGoal.h>
#include <cmath>
#include <memory>
#include "Names.h"
#include "HudTitle.h"
void runtime47(const std::string&);
// Other SDK headers can include platform headers. Guard the new headers too.
#ifdef ERROR
#undef ERROR
#endif
#include "Fleet.h"
#include <qsf/plugin/QsfJobs.h>
#ifdef ERROR
#undef ERROR
#endif
#include <qsf/log/LogSystem.h>
#ifdef ERROR
#undef ERROR
#endif
void publish47(const std::string&);
namespace {
std::string safe47(const std::string& value){
    std::string s;
    for(char c:value){
        if(s.size()>=120) break;
        s+=(c>=32 && c<127 && c!='"' && c!=92)?c:'_';
    }
    return s;
}
struct Scanner47 {
    qsf::MessageProxy startMsg, endMsg;
    qsf::JobProxy job, probe;
    bool firstTick=true, firstProbe=true;
    bool mapAuditDone=false;
    bool active=false, fallbackTried=false;
    typedef std::chrono::steady_clock Clock;
    Clock::time_point next;
    std::string session;
    VehicleNames50 names;
    HudTitle51 panel;
    Fleet52 fleet;
    StartupGuard77 startup;
    boost::signals2::scoped_connection logConnection;
    std::string ack,result;
    std::string execute49(qsf::Entity& e,const glm::vec3& d,const glm::vec3& pos){
        if(!e.getComponent<em5::RoadVehicleComponent>() || !em5::EntityHelper(e).isSquadVehicleInValidState()) return "invalid";
        auto* actions=e.getComponent<qsf::ActionComponent>();
        if(!actions || !actions->getPlan().isEmpty()) return "busy";
        float dx=d.x-pos.x, dz=d.z-pos.z;
        if(!(dx*dx+dz*dz>=1.f && dx*dx+dz*dz<=100000000.f && std::abs(d.y)<1000000.f)) return "range";
        qsf::logic::TargetPoint point(glm::vec3(d.x,d.y,d.z),false,0.f,2.f);
        std::unique_ptr<qsf::ai::ReachSinglePointGoal> goal(new qsf::ai::ReachSinglePointGoal(point));
        auto& move=actions->pushAction<em5::MoveAction>(em5::action::COMMAND_STD,qsf::action::APPEND_TO_BACK);
        move.init(goal.release());
        return "accepted";
    }
    void onEngineLog(const qsf::LogMessage& msg){
        try {if(startup.observe(msg.message,msg.severityLevel==qsf::LogMessage::ERROR))runtime47("ENGINE "+msg.message);}
        catch(...) {}
    }
    void init(){
        try {
            logConnection=QSF_LOG.NewMessage.connect(boost::bind(&Scanner47::onEngineLog,this,_1));
            runtime47("PREFLIGHT engine log observer attached");
        } catch(...){runtime47("PREFLIGHT engine log observer unavailable; spawn blocked");}
        runtime47("STARTUP register start="+std::to_string(startMsg.registerAt(qsf::MessageConfiguration(em5::Messages::GAME_STARTUP_FINISHED),boost::bind(&Scanner47::start,this,_1))));
        runtime47("STARTUP register stop="+std::to_string(endMsg.registerAt(qsf::MessageConfiguration(em5::Messages::GAME_SHUTDOWN_STARTING),boost::bind(&Scanner47::stop,this,_1))));
        runtime47("STARTUP realtime probe="+std::to_string(probe.registerAt(qsf::QsfJobs::REALTIME_GENERAL,boost::bind(&Scanner47::poll,this,_1))));
    }
    void poll(const qsf::JobArguments&){
        if(firstProbe){firstProbe=false;runtime47("REALTIME first callback");}
        if(active || fallbackTried)return;
        auto* gui=em5::EmergencyGui::getInstance();
        if(!gui || !gui->tryGetIngameHud() || !em5::Game::getInstance())return;
        fallbackTried=true;
        runtime47("REALTIME game and HUD detected; fallback simulation registration");
        begin();
    }
    void start(const qsf::MessageParameters&){
        runtime47("GAME_STARTUP_FINISHED");
        begin();
    }
    void begin(){
        if(active)return;
        session=std::to_string(std::chrono::system_clock::now().time_since_epoch().count());
        names.clear(); panel=HudTitle51();
        ack.clear(); result.clear(); next=Clock::now();
        active=job.registerAt(em5::Jobs::SIMULATION_LOGIC,boost::bind(&Scanner47::tick,this,_1));
        runtime47("SIMULATION register="+std::to_string(active));
    }
    void stop(const qsf::MessageParameters&){
        runtime47("GAME_SHUTDOWN_STARTING");
        active=false; firstTick=true; fallbackTried=true;
        job.unregister();
        fleet.close();
        startup.reset();
        mapAuditDone=false;
        if(!names.entries.empty()) names.reset(QSF_MAINMAP);
        publish47("");
    }
    void tick(const qsf::JobArguments&){
        if(firstTick){firstTick=false;runtime47("SIMULATION first callback");}
        try {
            fleet.update(QSF_MAINMAP,startup);
            if(startup.snapshot().ready() && Fleet52::isHannover(QSF_MAINMAP))fleet.station.update(QSF_MAINMAP);
            panel.update(names);
        } catch(...){runtime47("UI/station exception");panel.state="error";fleet.station.message="Wachen-Testfahrt fehlgeschlagen";}
        if(Clock::now()<next) return;
        next=Clock::now()+std::chrono::milliseconds(950);
        try {
            auto& map=QSF_MAINMAP;
            auto id=map.getGlobalAssetId();
            static std::string lastMap;
            if(lastMap!=std::to_string(id)){lastMap=std::to_string(id);runtime47("MAP "+lastMap+" "+qsf::AssetProxy(id).getLocalAssetName());}
            if(!mapAuditDone && MapAudit8::isHannover(map) && startup.snapshot().finished){
                mapAuditDone=true;
                MapAudit8::report(map);
            }
            names.sync(map,session,std::to_string(id));
            Drive49 d{};
            bool issue=takeDrive49(d) && d.session==session && d.mapId==std::to_string(id) && d.token!=ack;
            if(issue){
                ack=d.token;
                result="missing";
                if(Clock::now()-d.stamp>std::chrono::seconds(3)){result="expired"; issue=false;}
            }
            std::ostringstream s;
            s.imbue(std::locale::classic());
            s<<R"({"session":")"<<session<<R"(","map":")"<<id<<R"(","name":")"
             <<safe47(qsf::AssetProxy(id).getLocalAssetName())<<R"(","vehicles":[)";
            fleet.rows.clear();
            unsigned count=0;
            const auto& units=qsf::ComponentMapQuery(map).getAllInstances<em5::CommandableComponent>();
            for(em5::CommandableComponent* unit:units){
                auto& e=unit->getEntity();
                em5::EntityHelper helper(e);
                if(!helper.isSquadVehicle() || !helper.isUnitFromLocalPlayer()) continue;
                auto* t=e.getComponent<qsf::TransformComponent>();
                if(!t) continue;
                const auto& p=t->getPosition();
                fleet.record(e,*unit,names.wanted);
                if(issue && std::to_string(e.getId())==d.entity){
                    issue=false;
                    result="error";
                    glm::vec3 goal(0.f);
                    result="blocked";
                    if(startup.snapshot().ready() && Fleet52::isHannover(map) && unit->isAmbulanceRTW() && fleet.authorize(e.getId(),d,goal)){
                        result=execute49(e,goal,p);
                    }
                    fleet.receipts[e.getId()]=Fleet52::Reply{d.token,result};
                    fleet.info="Klinik "+d.hospital+" / "+result;
                }
                const std::string named=names.apply(e);
                if(count++) s<<',';
                s<<R"({"id":")"<<e.getId()<<R"(","type":")"<<safe47(unit->isAmbulanceRTW()?"RTW":unit->getUnitTagsAsString())
                 <<R"(","gameName":")"<<named<<R"(","x":)"<<p.x<<R"(,"y":)"<<p.y<<R"(,"z":)"<<p.z;
                auto ask=fleet.open.find(e.getId());
                if(ask!=fleet.open.end())s<<R"(,"request":")"<<ask->second.ticket<<R"(","bound":")"<<ask->second.uid<<'"';
                auto receipt=fleet.receipts.find(e.getId());
                if(receipt!=fleet.receipts.end())s<<R"(,"receipt":")"<<receipt->second.ticket<<R"(","outcome":")"<<receipt->second.state<<'"';
                s<<'}';
                if(count>=256) break;
            }
            fleet.prune();
            s<<"],\"sites\":[";
            bool comma=false;
            for(const auto& site:fleet.sites){if(comma)s<<',';s<<'"'<<site.first<<'"';comma=true;}
            s<<R"(],"hudState":")"<<panel.state<<R"(","hudId":")"<<panel.selected<<R"(","hudTitle":")"<<panel.title<<R"(","driver":52,"ack":")"<<ack<<R"(","result":")"<<result<<R"("})";
            publish47(s.str());
        }catch(...){ runtime47("SCAN exception"); publish47(""); }
    }
    ~Scanner47(){logConnection.disconnect();probe.unregister();job.unregister(); startMsg.unregister(); endMsg.unregister();}
};
Scanner47* scanner47=nullptr;
bool start47(){
    runtime47("PLUGIN START 0.71.1-Test8A-MapAudit");
    scanner47=new Scanner47();
    scanner47->init();
    if(hannoverStart()) return true;
    delete scanner47; scanner47=nullptr; return false;
}
void stop47(){delete scanner47; scanner47=nullptr; hannoverStop();}
}
// Restore WinGDI macro only after all SDK enum accesses in this header.
#pragma pop_macro("ERROR")

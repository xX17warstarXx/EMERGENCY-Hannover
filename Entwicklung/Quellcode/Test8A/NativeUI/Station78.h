#pragma once
// EMERGENCY Hannover 0.78: limited FRW 5 turnout test.
// This is an intentionally constrained visual yard-movement prototype; it is
// NOT an AI navigation route, and must never be used for remote dispatch.
#include <map>
#include <vector>
#include <string>
#include <chrono>
#include <cmath>
#include <algorithm>
#include <glm/glm.hpp>
#include <glm/gtc/quaternion.hpp>
#include <em5/map/EntityHelper.h>
#include <em5/command/component/CommandableComponent.h>
#include <em5/component/vehicle/RoadVehicleComponent.h>
#include <qsf/map/Map.h>
#include <qsf/map/Entity.h>
#include <qsf/component/base/TransformComponent.h>
#include <qsf/logic/action/ActionComponent.h>

struct Station78 {
    typedef unsigned long long Id;
    typedef std::chrono::steady_clock Clock;
    struct Run {
        std::size_t next = 1;
        Clock::time_point last;
        float groundY = 0.30f;
    };
    Id toStage = 0;
    Id toDepart = 0;
    Id staged = 0;
    std::map<Id, Run> active;
    std::string message = "Wache 5: bereit";

    // Surveyed OSM way 978597436: private fire brigade access driveway
    // between the yard and Karl-Wiechert-Allee, map-local X/Z in metres.
    // Y is a provisional rendering offset because the map has no verified
    // drivable street network or precise terrain heights at the station.
    static glm::vec3 node(std::size_t index, float y) {
        static const float points[][2] = {
            {-1199.97f,-523.90f},
            {-1204.10f,-533.18f},
            {-1209.00f,-544.55f},
            {-1212.33f,-551.65f},
            {-1213.49f,-554.26f}
        };
        const std::size_t i = (std::min)(index, sizeof(points)/sizeof(points[0])-1);
        return glm::vec3(points[i][0],y,points[i][1]);
    }
    static std::size_t count() { return 5; }
    static bool isFireVehicle(qsf::Entity& e) {
        auto* c = e.getComponent<em5::CommandableComponent>();
        if (!c || !e.getComponent<em5::RoadVehicleComponent>()) return false;
        if (!c->hasUnitTag(em5::CommandableComponent::UNITTAG_DEPARTMENT_FIREFIGHTERS)) return false;
        em5::EntityHelper helper(e);
        return helper.isSquadVehicle() && helper.isUnitFromLocalPlayer() && helper.isSquadVehicleInValidState();
    }
    static bool idle(qsf::Entity& e) {
        auto* action = e.getComponent<qsf::ActionComponent>();
        return action && action->getPlan().isEmpty();
    }
    void requestStage(Id id) { if (id) toStage = id; }
    void requestDepart(Id id) { if (id) toDepart = id; }
    void clear() {
        active.clear(); toStage=0; toDepart=0; staged=0; message="Wache 5: bereit";
    }
    static bool inStationYard(const glm::vec3& p) {
        const float dx=p.x+1207.f, dz=p.z+539.f;
        return dx*dx+dz*dz < 110.f*110.f;
    }
    static void turnTo(qsf::TransformComponent& t, const glm::vec3& dir) {
        if (dir.x*dir.x+dir.z*dir.z<0.0001f) return;
        // EM5 model forward axis orientation is asset-dependent.
        const float yaw = std::atan2(dir.x, dir.z);
        t.setRotation(glm::angleAxis(yaw,glm::vec3(0.f,1.f,0.f)));
    }
    void update(qsf::Map& map) {
        if (staged && !map.getEntityById(staged)) staged=0;
        if (toStage) {
            Id id=toStage; toStage=0;
            qsf::Entity* e=map.getEntityById(id);
            if (!e || !isFireVehicle(*e)) message="Bereitstellen: kein steuerbares Feuerwehrfahrzeug";
            else if (!idle(*e)) message="Bereitstellen: Fahrzeug ist noch beschaeftigt";
            else if (!active.empty() || (staged && staged!=id)) message="Bereitstellplatz belegt; Testfahrzeug zuerst ausruecken lassen";
            else if (active.count(id)) message="Bereitstellen: Fahrzeug rueckt bereits aus";
            else {
                auto* t=e->getComponent<qsf::TransformComponent>();
                if (!t) message="Bereitstellen: Fahrzeugposition fehlt";
                else {
                    const glm::vec3 start=node(0,0.30f);
                    t->setPosition(start);
                    turnTo(*t,node(1,0.30f)-start);
                    staged=id;
                    message="Testfahrzeug an der Zufahrt Wache 5 bereitgestellt";
                }
            }
        }
        if (toDepart) {
            Id id=toDepart; toDepart=0;
            qsf::Entity* e=map.getEntityById(id);
            if (!e || !isFireVehicle(*e)) message="Alarmierung: kein steuerbares Feuerwehrfahrzeug";
            else if (!idle(*e)) message="Alarmierung: Fahrzeug ist noch beschaeftigt";
            else if (active.count(id)) message="Alarmierung: Fahrzeug rueckt bereits aus";
            else if (staged!=id) message="Fahrzeug zuerst an Wache 5 bereitstellen";
            else {
                auto* t=e->getComponent<qsf::TransformComponent>();
                if (!t) message="Alarmierung: Fahrzeugposition fehlt";
                else if (glm::distance(t->getPosition(),node(0,t->getPosition().y))>4.f)
                    message="Fahrzeug zuerst an Wache 5 bereitstellen";
                else {
                    Run r;
                    r.last=Clock::now();
                    const auto p=t->getPosition();
                    // No abrupt vertical teleport during short turnout.
                    r.groundY=(std::max)(-0.2f,(std::min)(p.y,2.f));
                    active[id]=r;
                    staged=0;
                    message="Alarmiert: Fahrt auf der FRW-5-Zufahrt";
                }
            }
        }
        const auto now=Clock::now();
        for (auto it=active.begin(); it!=active.end();) {
            qsf::Entity* e=map.getEntityById(it->first);
            if (!e || !isFireVehicle(*e)) {it=active.erase(it);continue;}
            auto* t=e->getComponent<qsf::TransformComponent>();
            if (!t) {it=active.erase(it);continue;}
            Run& r=it->second;
            float dt=std::chrono::duration<float>(now-r.last).count();
            r.last=now;
            dt=(std::max)(0.f,(std::min)(dt,0.125f));
            float travel=dt*5.5f; // 20 km/h max; visual test, no AI/traffic collisions
            glm::vec3 pos=t->getPosition();
            while (travel>0.f && r.next<count()) {
                const glm::vec3 target=node(r.next,r.groundY);
                glm::vec3 diff=target-pos;
                const float distance=std::sqrt(diff.x*diff.x+diff.z*diff.z);
                if (distance<0.001f) {pos=target; ++r.next;continue;}
                turnTo(*t,diff);
                if (travel>=distance) {pos=target;travel-=distance;++r.next;}
                else {pos+=diff*(travel/distance);travel=0.f;}
            }
            t->setPosition(pos);
            if (r.next>=count()) {
                message="Fahrzeug steht vor Wache 5 am Ausfahrtspunkt";
                it=active.erase(it);
            } else ++it;
        }
    }
};

#pragma once
#ifdef ERROR
#undef ERROR
#endif
#ifdef TRANSPARENT
#undef TRANSPARENT
#endif
#include <qsf_ai/worldModel/WorldModelManager.h>
#include <qsf/map/Map.h>
#include <qsf/map/Entity.h>
#include <qsf/map/query/ComponentMapQuery.h>
#include <qsf/map/query/GroundMapQuery.h>
#include <qsf/renderer/mesh/MeshComponent.h>
#include <qsf/renderer/terrain/TerrainComponent.h>
#include <qsf/component/base/TransformComponent.h>
#include <qsf/asset/AssetProxy.h>
#include <glm/gtc/quaternion.hpp>
#include <sstream>
#include <locale>
#include <exception>
#include <cmath>
#include "RailSamples.h"
void runtime47(const std::string&);

// Read-only probes. Never acquire or create missing navigation worlds.
struct MapAudit8 {
    static bool isHannover(const qsf::Map& map){return map.getGlobalAssetId()==2109877558ULL;}
    static bool worldsReady(qsf::Map& map){
        const auto* wm=qsf::ComponentMapQuery(map).getFirstInstance<qsf::ai::WorldModelManager>();
        return wm && wm->isRunning() && wm->isLegalWorldId(0) && wm->isLegalWorldId(1);
    }
    static std::string vec(const glm::vec3& p){
        std::ostringstream s;s.imbue(std::locale::classic());s<<p.x<<","<<p.y<<","<<p.z;return s.str();
    }
    static void report(qsf::Map& map){
        runtime47("MAP8 begin read-only audit");
        qsf::ComponentMapQuery query(map);
        try {
            const auto* wm=query.getFirstInstance<qsf::ai::WorldModelManager>();
            runtime47(std::string("MAP8 WORLD manager=")+(wm?"present":"missing"));
            if(wm){
                runtime47("MAP8 WORLD manager_running="+std::to_string(wm->isRunning()));
                for(unsigned id=0;id<=5;++id)
                    runtime47("MAP8 WORLD id="+std::to_string(id)+" present="+std::to_string(wm->isLegalWorldId(id)));
            }
        } catch(const std::exception& e){runtime47(std::string("MAP8 WORLD error=")+e.what());}
          catch(...){runtime47("MAP8 WORLD error");}
        try {
            for(const auto id:{2109877578ULL,2109877579ULL,2109877580ULL}){
                const qsf::AssetProxy asset(static_cast<qsf::GlobalAssetId>(id));
                runtime47("MAP8 ASSET id="+std::to_string(id)+" valid="+std::to_string(asset.isValid())+
                    " cached="+std::to_string(asset.getCachedAsset()!=nullptr));
            }
            const auto& meshes=query.getAllInstances<qsf::MeshComponent>();
            runtime47("MAP8 MESH component_count="+std::to_string(meshes.size()));
            const auto* terrain=query.getFirstInstance<qsf::TerrainComponent>();
            const bool terrainReady=terrain && terrain->isRunning() && terrain->getOgreTerrainGroup();
            runtime47("MAP8 TERRAIN ready="+std::to_string(terrainReady));
            unsigned railway=0;
            unsigned logged=0;
            for(auto* mesh:meshes){
                if(!mesh)continue;
                const auto& asset=mesh->getMesh();
                const auto id=asset.getGlobalAssetId();
                // Include owned Hannover assets (all known 0.71 mesh IDs) and
                // any matching railway asset name; avoid dumping game assets.
                const bool rail=id==2109877579ULL ||
                    (asset.isValid() && asset.getLocalAssetName().find("h56_railway")!=std::string::npos);
                if(!rail && (id<2109877548ULL || id>2109877880ULL))continue;
                if(++logged>100)break;
                auto& entity=mesh->getEntity();
                const auto* tr=entity.getComponent<qsf::TransformComponent>();
                runtime47("MAP8 MESH entity="+std::to_string(entity.getId())+" asset="+std::to_string(id)+
                    " active="+std::to_string(mesh->isActive())+" running="+std::to_string(mesh->isRunning())+
                    " ogre="+std::to_string(mesh->getOgreEntity()!=nullptr)+" flags="+std::to_string(mesh->getVisibilityFlags()));
                if(tr)runtime47("MAP8 TRANSFORM entity="+std::to_string(entity.getId())+
                    " position="+vec(tr->getPosition())+" scale="+vec(tr->getScale())+
                    " quaternion="+std::to_string(tr->getRotation().w)+","+vec(glm::vec3(tr->getRotation().x,tr->getRotation().y,tr->getRotation().z)));
                if(!rail)continue;
                ++railway;
                if(!tr || !terrainReady || id!=2109877579ULL || railway>4){
                    runtime47("MAP8 RAIL terrain sampling skipped (prerequisite missing or nonreference mesh)");
                    continue;
                }
                // Coordinates are actual vertices of the 0.71 user railway
                // mesh, not arbitrary points. Transform to map world space.
                qsf::GroundMapQuery ground(map);
                for(const auto& sample:railSamples8){
                    const glm::vec3 local(sample[0],sample[1],sample[2]);
                    const glm::vec3 pos=tr->getPosition()+tr->getRotation()*(local*tr->getScale());
                    if(!std::isfinite(pos.x) || !std::isfinite(pos.y) || !std::isfinite(pos.z)){runtime47("MAP8 RAIL SAMPLE invalid transform");continue;}
                    float y=0.f;
                    runtime47("MAP8 RAIL SAMPLE begin position="+vec(pos));
                    const bool found=ground.getTerrainHeightAtXZPosition(pos.x,pos.z,y);
                    if(found)runtime47("MAP8 RAIL SAMPLE terrain="+std::to_string(y)+" rail_minus_terrain="+std::to_string(pos.y-y));
                    else runtime47("MAP8 RAIL SAMPLE terrain unavailable");
                }
            }
            runtime47("MAP8 RAIL placed_entities="+std::to_string(railway));
        } catch(const std::exception& e){runtime47(std::string("MAP8 MESH error=")+e.what());}
          catch(...){runtime47("MAP8 MESH error");}
        runtime47("MAP8 audit complete");
    }
};

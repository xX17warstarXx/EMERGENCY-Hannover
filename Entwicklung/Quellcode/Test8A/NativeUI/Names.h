#pragma once
#include "Drive.h"
#include <qsf/component/base/MetadataComponent.h>
#include <map>
#include <utility>

// Use the game's simulation thread for all entity operations.
struct VehicleNames50 {
    struct Entry {
        std::string label, original;
        bool written=false;
    };
    Names50 wanted;
    std::map<unsigned long long,Entry> entries;
    void clear(){
        entries.clear();
        wanted=Names50();
    }
    void reset(qsf::Map& map){
        for(const auto& item:entries){
            auto* e=map.getEntityById(item.first);
            if(e) restore(*e,item.second);
        }
        clear();
    }
    void restore(qsf::Entity& e,const Entry& entry){
        auto* meta=e.getComponent<qsf::MetadataComponent>();
        if(entry.written && meta && meta->getName()==entry.label)
            meta->setName(entry.original);
    }
    void sync(qsf::Map& map,const std::string& session,const std::string& mapId){
        Names50 fresh;
        if(consumeNames50(fresh) && fresh.session==session && fresh.mapId==mapId)
            wanted=std::move(fresh);
        if(wanted.session!=session || wanted.mapId!=mapId ||
            std::chrono::steady_clock::now()-wanted.stamp>std::chrono::seconds(8))
            wanted=Names50();
        for(auto it=entries.begin();it!=entries.end();){
            auto* e=map.getEntityById(it->first);
            if(!e || !wanted.labels.count(std::to_string(it->first)) ||
               !em5::EntityHelper(*e).isUnitFromLocalPlayer()){
                if(e) restore(*e,it->second);
                it=entries.erase(it);
            }else ++it;
        }
    }
    std::string apply(qsf::Entity& e){
        const auto it=wanted.labels.find(std::to_string(e.getId()));
        if(it==wanted.labels.end()) return "";
        Entry& state=entries[e.getId()];
        auto* meta=e.getComponent<qsf::MetadataComponent>();
        if(meta){
            if(!state.written || meta->getName()!=state.label) state.original=meta->getName();
            if(meta->getName()!=it->second) meta->setName(it->second);
            state.written=meta->getName()==it->second;
        }
        state.label=it->second;
        return state.written ? state.label : "";
    }
};

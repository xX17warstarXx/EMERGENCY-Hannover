#pragma once
#include <mutex>
#include <string>

// This guard is deliberately conservative. A "startup finished" line alone
// is not proof of success (0.71 emits it even after a startup failure).
struct StartupGuard77 {
    struct State {
        bool began=false, finished=false, error=false, world=false, eventPool=false, unitPool=false, hannover=false;
        bool ready() const { return began && finished && hannover && !error && !world && !eventPool && !unitPool; }
        std::string reason() const {
            if(world) return "Weltmodelle / Navigation fehlen";
            if(eventPool || unitPool) return "Hannover-Freeplay-Pools fehlen";
            if(error) return "Spielstart fehlgeschlagen";
            if(!began || !finished || !hannover) return "Hannover-Spielstart nicht verifiziert";
            return "";
        }
    };
    mutable std::mutex mutex;
    State state;
    void reset(){std::lock_guard<std::mutex> lock(mutex);state=State();}
    State snapshot() const {std::lock_guard<std::mutex> lock(mutex);return state;}
    // Called from QSF LogSystem::NewMessage; no calls back into QSF.
    bool observe(const std::string& msg,bool isError){
        std::lock_guard<std::mutex> lock(mutex);
        if(msg.find("Game startup...")!=std::string::npos){
            state=State();state.began=true;return true;
        }
        if(!state.began)return false;
        const bool startupError=(!state.finished && isError) || msg.find("Failed to startup game")!=std::string::npos;
        if(startupError)state.error=true;
        if(!state.finished && msg.find("Map:")!=std::string::npos &&
           msg.find("em5/map/default/hannover")!=std::string::npos){state.hannover=true;return true;}
        if(msg.find("Game startup finished")!=std::string::npos){state.finished=true;return true;}
        if(msg.find("unknown world model")!=std::string::npos ||
           msg.find("Unable to update free ground area navigation map")!=std::string::npos){state.world=true;return true;}
        if(msg.find("hannover_freeplay_eventpool")!=std::string::npos &&
           (isError || msg.find("unknown")!=std::string::npos || msg.find("no event pool")!=std::string::npos)){
            state.eventPool=true;return true;
        }
        if(msg.find("hannover_freeplay_unitpool")!=std::string::npos &&
           (isError || msg.find("unknown")!=std::string::npos)){state.unitPool=true;return true;}
        return startupError;
    }
};

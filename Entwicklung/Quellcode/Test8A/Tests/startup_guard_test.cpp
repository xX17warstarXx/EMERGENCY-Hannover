#include "../NativeUI/StartupGuard.h"
#include <cassert>
#include <fstream>
#include <iostream>

static void begin(StartupGuard77& g) {
    g.observe("Game startup...",false);
    g.observe(" - Map: \"em5/map/default/hannover\"",false);
}
int main(int argc,char** argv){
    StartupGuard77 g;
    assert(!g.snapshot().ready());
    g.observe("Game startup finished (754 ms)",false);
    assert(!g.snapshot().ready());
    begin(g);
    assert(!g.snapshot().ready());
    g.observe("Game startup finished (754 ms)",false);
    assert(g.snapshot().ready());
    g.observe("trying to access unknown world model with id 1",true);
    assert(!g.snapshot().ready());
    begin(g);
    g.observe("The unit pool \"hannover_freeplay_unitpool\" is unknown. Loading default unit pool.",false);
    g.observe("Game startup finished (754 ms)",false);
    assert(!g.snapshot().ready() && g.snapshot().unitPool);
    begin(g);
    g.observe("There is no event pool with the key: hannover_freeplay_eventpool",true);
    g.observe("Game startup finished",false);
    assert(!g.snapshot().ready() && g.snapshot().eventPool);
    begin(g);
    g.observe("Failed to startup game: trying to access unknown world model with id 0",true);
    g.observe("Game startup finished",false);
    assert(!g.snapshot().ready() && g.snapshot().world);
    g.reset();
    assert(!g.snapshot().ready());
    g.observe("Game startup...",false);
    g.observe(" - Map: em5/map/default/berlin",false);
    g.observe("Game startup finished",false);
    assert(!g.snapshot().ready());
    if(argc>1){
        std::ifstream log(argv[1]);
        assert(log.good());
        g.reset();
        std::string line;
        while(std::getline(log,line))g.observe(line,line.find("[QSF error]")!=std::string::npos);
        auto state=g.snapshot();
        assert(state.began && state.finished && state.hannover && state.eventPool && state.unitPool && state.world && state.error);
        assert(!state.ready());
        std::cout<<"Original Test6 QSF log: BLOCKED (world models, both pools, startup failure)\n";
    }
    const unsigned int localId=2900000000U;
    assert("ORDERINFO selected prefab="+std::to_string(localId)=="ORDERINFO selected prefab=2900000000");
    std::cout<<"Guard and numeric ID tests passed\n";
}

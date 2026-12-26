#pragma once
#undef TRANSPARENT
#pragma warning(push)
#pragma warning(disable: 4244 4267 4251 4275 4800 4996)
#include <em5/game/Game.h>
#include <em5/game/selection/SelectionManager.h>
#include <em5/gui/EmergencyGui.h>
#include <em5/gui/IngameHud.h>
#include <em5/gui/hud/selection/SelectionWindowVehicle.h>
#include <Rocket/Core/ElementDocument.h>
#pragma warning(pop)
#include <string>
#include <chrono>

// Retain strings only. The game may recreate the document on any selection change.
struct HudTitle51 {
    typedef Rocket::Core::Element Element;
    std::string original, replacement, state, selected, title;
    std::chrono::steady_clock::time_point next{};
    static std::string key(const std::string& s){
        std::string out;
        for(char c:s){
            if(c>='A' && c<='Z') out+=static_cast<char>(c+32);
            else if(c>='a' && c<='z') out+=c;
        }
        return out;
    }
    static int score(const std::string& text,const std::string& attributes){
        const std::string a=key(attributes),value=key(text);
        if(value.empty()) return 0;
        static const char* const types[]={"notarzteinsatzfahrzeug","rettungswagen","rettungstransportwagen",
            "notarztfahrzeug","tanklschfahrzeug","drehleiterfahrzeug","drehleiter",
            "rstwagen","streifenwagen","gruppenkraftwagen","krankenwagen","krankentransportwagen",
            "ambulance","emergencydoctorsvehicle","emergencydoctorvehicle","rtw","nef","tlf","dlk"};
        for(auto t:types) if(value==t) return 120;
        if(a.find("unitname")!=std::string::npos || a.find("vehiclename")!=std::string::npos ||
           a.find("entityname")!=std::string::npos || a.find("unittitle")!=std::string::npos ||
           a.find("vehicletitle")!=std::string::npos) return 100;
        if(a.find("name")!=std::string::npos || a.find("title")!=std::string::npos) return 70;
        if(value.find("fahrzeug")!=std::string::npos || value.find("wagen")!=std::string::npos) return 60;
        return 0;
    }
    struct Match { Element* node=nullptr; int rank=0; bool tied=false; std::string text; };
    void find(Element& node,Match& m,int depth){
        if(depth>32 || !node.IsVisible()) return;
        const int n=node.GetNumChildren();
        if(n==1 && node.GetChild(0) && node.GetChild(0)->GetNumChildren()==0){
            const std::string text=node.GetInnerRML().CString();
            if(!text.empty() && text.size()<160 && text.find('<')==std::string::npos){
                std::string attrs=node.GetId().CString();
                attrs+=" "; attrs+=node.GetClassNames().CString();
                const int rank=(!replacement.empty() && text==replacement)?150:score(text,attrs);
                if(rank>m.rank){m.node=&node;m.rank=rank;m.tied=false;m.text=text;}
                else if(rank && rank==m.rank) m.tied=true;
            }
        }
        for(int i=0;i<n;++i){
            auto* child=node.GetChild(i);
            if(child && child->GetNumChildren()>0) find(*child,m,depth+1);
        }
    }
    void apply(Element& document,const std::string& desired){
        Match m;
        find(document,m,0);
        title.clear();
        if(!m.node || m.tied){state=m.tied?"ambiguous":"no-title";return;}
        if(!replacement.empty() && m.text!=replacement){replacement.clear();original.clear();}
        if(desired.empty()){
            if(!replacement.empty() && m.text==replacement && !original.empty())
                m.node->SetInnerRML(Rocket::Core::String(original.c_str()));
            replacement.clear();original.clear();state="original";return;
        }
        if(replacement.empty()) original=m.text;
        if(m.text!=desired) m.node->SetInnerRML(Rocket::Core::String(desired.c_str()));
        replacement=desired;
        if(std::string(m.node->GetInnerRML().CString())==desired){title=desired;state="ok";}
        else state="not-applied";
    }
    void update(const VehicleNames50& names){
        auto now=std::chrono::steady_clock::now();
        if(now<next) return;
        next=now+std::chrono::milliseconds(80);
        selected.clear();title.clear();state="idle";
        auto& selection=em5::Game::getInstanceSafe().getSelectionManager();
        std::string desired;
        if(selection.getSelectionSize()==1){
            auto id=selection.getSelectedId();
            selected=std::to_string(id);
            auto it=names.entries.find(id);
            if(it!=names.entries.end()) desired=it->second.label;
        }
        if(desired.empty() && replacement.empty()) return;
        auto* hud=em5::EmergencyGui::getInstanceSafe().tryGetIngameHud();
        state="hidden";
        if(!hud) return;
        auto& window=hud->getSelectionWindowVehicle();
        auto* doc=window.getRocketCoreElementDocument();
        if(doc && window.isVisible()) apply(*doc,desired);
    }
};

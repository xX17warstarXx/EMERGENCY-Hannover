#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <winhttp.h>
#pragma comment(lib,"winhttp.lib")
#include "BoostHandlers.h"
#include <boost/property_tree/json_parser.hpp>
#include <fstream>
#include <sstream>
#include <thread>
#include <stdexcept>
#include <mutex>
static std::mutex guard47;
#include "Drive.h"
static Names50 incoming50;
static bool dirty50=false;
bool consumeNames50(Names50& out){
    std::lock_guard<std::mutex> lock(guard47);
    if(!dirty50) return false;
    out=std::move(incoming50);
    dirty50=false;
    return true;
}
static Drive49 queue49;
bool takeDrive49(Drive49& d){
    std::lock_guard<std::mutex> lock(guard47);
    if(queue49.token.empty()) return false;
    d=queue49;
    queue49.token.clear();
    return true;
}
static std::string pending47;
void publish47(const std::string& data){
    std::lock_guard<std::mutex> lock(guard47);
    pending47=data;
}
void runtime47(const std::string& msg){
    try {
        static std::mutex logGuard;
        std::lock_guard<std::mutex> lock(logGuard);
        wchar_t tmp[MAX_PATH+1]={};
        DWORD len=GetTempPathW(MAX_PATH,tmp);
        if(!len || len>=MAX_PATH)return;
        std::ofstream out((std::wstring(tmp)+L"Hannover-0711-Test8A.log").c_str(),std::ios::app);
        out<<GetCurrentProcessId()<<" "<<GetTickCount64()<<" "<<msg<<std::endl;
    } catch(...) {}
}
namespace {
HANDLE stopEvent = NULL;
std::thread* worker = nullptr;
struct Http {
    HINTERNET h;
    explicit Http(HINTERNET x): h(x) { if(!x) throw std::runtime_error("HTTP"); }
    ~Http(){ WinHttpCloseHandle(h); }
};
std::string fetch(unsigned long long seq, std::string* data=nullptr) {
    Http session(WinHttpOpen(L"Hannover/0.52",WINHTTP_ACCESS_TYPE_NO_PROXY,NULL,NULL,0));
    if(!WinHttpSetTimeouts(session.h,900,900,900,900)) throw std::runtime_error("timeout");
    Http server(WinHttpConnect(session.h,L"127.0.0.1",8765,0));
    std::wstring path=L"/bridge/events?after="+std::to_wstring(seq);
    if(data) path=L"/bridge/telemetry";
    Http request(WinHttpOpenRequest(server.h,data?L"POST":L"GET",path.c_str(),NULL,NULL,NULL,0));
    DWORD len=data?static_cast<DWORD>(data->size()):0;
    DWORD deny=WINHTTP_DISABLE_REDIRECTS|WINHTTP_DISABLE_COOKIES;
    DWORD code=0,size=sizeof(code);
    if(!WinHttpSetOption(request.h,WINHTTP_OPTION_DISABLE_FEATURE,&deny,sizeof(deny)) ||
       !WinHttpSendRequest(request.h,L"Content-Type: application/json",static_cast<DWORD>(-1),len?&(*data)[0]:NULL,len,len,0) ||
       !WinHttpReceiveResponse(request.h,NULL) ||
       !WinHttpQueryHeaders(request.h,WINHTTP_QUERY_STATUS_CODE|WINHTTP_QUERY_FLAG_NUMBER,NULL,&code,&size,NULL)
       || code!=200) throw std::runtime_error("GET");
    std::string result;
    char buffer[4096];
    DWORD read=0;
    while(WaitForSingleObject(stopEvent,0)==WAIT_TIMEOUT){
        if(!WinHttpReadData(request.h,buffer,sizeof(buffer),&read)) throw std::runtime_error("read");
        if(!read) return result;
        result.append(buffer,read);
        if(result.size()>2097152) break;
    }
    throw std::runtime_error("limit");
}
std::string field(std::string v){
    if(v.size()>96) v.resize(96);
    for(char& c:v) if(c<' ' || c==127) c='?';
    return v;
}
void run(){
    try {
        wchar_t tmp[MAX_PATH+1]={};
        DWORD n=GetTempPathW(MAX_PATH,tmp);
        if(!n || n>=MAX_PATH) return;
        std::ofstream log((std::wstring(tmp)+L"Hannover-052.log").c_str());
        log<<"START 0.52 PID "<<GetCurrentProcessId()<<std::endl;
        unsigned long long after=0;
        int state=0;
        int sent=0;
        std::map<std::string,std::string> previous50;
        do {
            std::string snapshot;
            {std::lock_guard<std::mutex> lock(guard47); snapshot.swap(pending47);}
            if(!snapshot.empty()){
                try {
                    std::istringstream reply(fetch(0,&snapshot));
                    boost::property_tree::ptree response;
                    boost::property_tree::read_json(reply,response);
                    if(response.count("clinic")){
                        const auto& a=response.get_child("clinic");
                        Drive49 d;
                        d.token=a.get<std::string>("request");
                        d.session=a.get<std::string>("session");
                        d.entity=a.get<std::string>("id");
                        d.mapId=a.get<std::string>("map");
                        d.uid=a.get<std::string>("unit"); d.hospital=a.get<std::string>("hospital");
                        d.stamp=std::chrono::steady_clock::now();
                        if(!d.token.empty() && d.token.size()<=24 && d.token.find_first_not_of("0123456789")==std::string::npos){
                            std::lock_guard<std::mutex> lock(guard47);
                            queue49=d;
                            log<<"KLINIK "<<d.token<<" Fahrzeug "<<field(d.entity)<<std::endl;
                        }
                    }
                    if(response.count("naming")){
                        const auto& names=response.get_child("naming");
                        Names50 fresh;
                        fresh.session=names.get<std::string>("session");
                        fresh.mapId=names.get<std::string>("map");
                        fresh.stamp=std::chrono::steady_clock::now();
                        for(const auto& row:names.get_child("labels")){
                            auto key=row.second.get<std::string>("entity");
                            auto value=row.second.get<std::string>("name");
                            if(!key.empty() && key.size()<=20 && key.find_first_not_of("0123456789")==std::string::npos
                              && !value.empty() && value.size()<=64 && value.find_first_not_of("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz ./_-")==std::string::npos)
                            {
                                std::string uid=row.second.get<std::string>("unit","");
                                std::string org=row.second.get<std::string>("org","");
                                if(uid.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")!=std::string::npos) continue;
                                fresh.labels[key]=value; fresh.uid[key]=uid; fresh.org[key]=org;
                            }
                        }
                        if(previous50!=fresh.labels){
                            log<<"NAMEN "<<fresh.labels.size()<<std::endl;
                            for(const auto& row:fresh.labels) log<<row.first<<" -> "<<row.second<<std::endl;
                            previous50=fresh.labels;
                        }
                        std::lock_guard<std::mutex> lock(guard47);
                        incoming50=std::move(fresh); dirty50=true;
                    }
                    if(sent!=1) log<<"TELEMETRIE OK "<<snapshot.substr(0,200)<<std::endl;
                    sent=1;
                }catch(...){
                    if(sent!=2) log<<"TELEMETRIE FEHLER - Leitstelle 0.52 pruefen"<<std::endl;
                    sent=2;
                }
            }
            try {
                std::istringstream input(fetch(after));
                boost::property_tree::ptree root;
                boost::property_tree::read_json(input,root);
                if(root.get<int>("version")!=1) throw std::runtime_error("version");
                auto cursor=root.get<unsigned long long>("cursor");
                const auto& events=root.get_child("events");
                if(state!=1) log<<"ONLINE Bridge v1"<<std::endl;
                state=1;
                if(cursor<after){ after=0; log<<"RESET"<<std::endl; continue; }
                for(const auto& item:events){
                    const auto& event=item.second;
                    auto seq=event.get<unsigned long long>("seq");
                    if(seq<=after) continue;
                    if(seq>cursor) throw std::runtime_error("seq");
                    log<<"#"<<seq<<" "<<field(event.get<std::string>("type","?"))
                       <<" unit="<<field(event.get<std::string>("unit","-"))
                       <<" status="<<field(event.get<std::string>("status","-"))
                       <<" incident="<<field(event.get<std::string>("incident","-"))<<std::endl;
                    after=seq;
                }
            } catch(const std::logic_error& e) {
                if(state!=3) log<<"Prueffehler "<<field(e.what())<<std::endl;
                state=3;
            } catch(...) {
                if(state!=2) log<<"OFFLINE oder ungueltige Antwort auf Port 8765"<<std::endl;
                state=2;
            }
        } while(WaitForSingleObject(stopEvent,1000)==WAIT_TIMEOUT);
        log<<"STOP"<<std::endl;
    } catch(...) {}
}
}
bool hannoverStart(){
    runtime47("Standalone: external bridge disabled");
    return true;
}
bool hannoverStartNetworkUnused(){
    if(worker) return true;
    stopEvent=CreateEventW(NULL,TRUE,FALSE,NULL);
    if(!stopEvent) return false;
    try{ worker=new std::thread(run); return true; }
    catch(...){ CloseHandle(stopEvent); stopEvent=NULL; return false; }
}
void hannoverStop(){
    if(!worker) return;
    SetEvent(stopEvent);
    worker->join();
    delete worker;
    worker=nullptr;
    CloseHandle(stopEvent);
    stopEvent=NULL;
}

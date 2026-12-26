#pragma once
#include <string>
#include <chrono>
struct Drive49 {
    std::string token, session, mapId, entity;
    std::string uid,hospital;
    std::chrono::steady_clock::time_point stamp;
};
bool takeDrive49(Drive49&);
#include <map>
struct Names50 {
    std::string session, mapId;
    std::map<std::string,std::string> labels,uid,org;
    std::chrono::steady_clock::time_point stamp;
};
bool consumeNames50(Names50&);

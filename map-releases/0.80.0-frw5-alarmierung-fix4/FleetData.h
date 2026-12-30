#pragma once
struct HannoverSlot { const char* call; const char* type; const char* detail; const char* keys; int dept; const char* place; float x,y,z,yaw; };
static const HannoverSlot FLEET[] = {
  {"FL Hannover 05/11-01", "ELW", "C-Dienst", "ELW", 0, "Front 1", -1228.7086724f, 0.2570000f, -514.4371383f, 5.1403295f},
  {"FL Hannover 05/48-01", "HLF 20", "5A", "HLF20|HLF|TLF", 0, "Front 2", -1226.6129329f, 0.2570000f, -509.8425354f, 5.1403295f},
  {"FL Hannover 05/48-02", "HLF 20", "5B", "HLF20|HLF|TLF", 0, "Front 3", -1224.5171933f, 0.2570000f, -505.2479325f, 5.1403295f},
  {"FL Hannover 05/30-01", "DLK 23/12", "Drehleiter", "DLK", 0, "Front 4", -1222.4214538f, 0.2570000f, -500.6533296f, 5.1403295f},
  {"FL Hannover 05/27-01", "GTLF 10000", "Gross-Tankloeschfahrzeug", "GTLF10000|GTLF|TLF", 0, "Front 5", -1220.3257143f, 0.2570000f, -496.0587267f, 5.1403295f},
  {"FL Hannover 05/38-01", "TMB 54", "Teleskopmast", "TMB54|TMB|TFMB", 0, "Front 6", -1218.2299747f, 0.2570000f, -491.4641238f, 5.1403295f},
  {"FL Hannover 05/53-01", "FwK 60", "Feuerwehrkran", "FWK60|FWK|KF", 0, "Front 7", -1216.1342352f, 0.2570000f, -486.8695209f, 5.1403295f},
  {"FL Hannover 05/67-01", "WLF-K", "Wechsellader", "WLF-K|WLF", 0, "Front 8", -1214.0384957f, 0.2570000f, -482.2749180f, 5.1403295f},
  {"FL Hannover 05/10-01", "MZF", "Mehrzweckfahrzeug", "MZF", 0, "Hof Nord 1", -1204.2344510f, 0.2570000f, -525.6005826f, 1.9987369f},
  {"FL Hannover 05/10-02", "KdoW", "Hoehenrettung", "KdoW|KDOW", 0, "Hof Nord 2", -1202.1387115f, 0.2570000f, -521.0059797f, 1.9987369f},
  {"FL Hannover 05/10-03", "KdoW", "Fuehrung", "KdoW|KDOW", 0, "Hof Nord 3", -1200.0429720f, 0.2570000f, -516.4113768f, 1.9987369f},
  {"FL Hannover 05/10-04", "KdoW", "B-Dienst Ost", "KdoW|KDOW", 0, "Hof Nord 4", -1197.9472324f, 0.2570000f, -511.8167739f, 1.9987369f},
  {"FL Hannover 05/59-01", "GW-H", "Hoehenrettung", "GW-H|GW-Hoehenrettung", 0, "Hof Nord 5", -1195.8514929f, 0.2570000f, -507.2221710f, 1.9987369f},
  {"FL Hannover 05/59-02", "GW-KFZ", "KFZ-Service", "GW-KFZ", 0, "Hof Nord 6", -1193.7557534f, 0.2570000f, -502.6275681f, 1.9987369f},
  {"FL Hannover 06/11-01", "ELW", "Hintergrund-Loeschzug", "ELW", 0, "Hof Sued 1", -1179.0850023f, 0.2570000f, -542.5126413f, 5.1403295f},
  {"FL Hannover 06/30-01", "DLK", "Hintergrund-Loeschzug", "DLK", 0, "Hof Sued 2", -1177.1137622f, 0.2570000f, -538.1909851f, 5.1403295f},
  {"FL Hannover 06/48-01", "HLF 20", "6A / Hintergrund", "HLF20|HLF|TLF", 0, "Hof Sued 3", -1175.1425220f, 0.2570000f, -533.8693289f, 5.1403295f},
  {"FL Hannover 06/48-02", "HLF 20", "6B / Hintergrund", "HLF20|HLF|TLF", 0, "Hof Sued 4", -1173.1712818f, 0.2570000f, -529.5476727f, 5.1403295f},
  {"FL Hannover 05/83-01", "RTW", "Rettungsdienst", "RTW", 1, "Hof Sued 5", -1171.2000417f, 0.2570000f, -525.2260165f, 5.1403295f},
  {"FL Hannover 05/83-09", "RTW", "Reserve", "RTW", 1, "Hof Sued 6", -1169.2288015f, 0.2570000f, -520.9043603f, 5.1403295f},
  {"FL Hannover 05/87-01", "ITW", "Intensivtransport", "ITW|RTW", 1, "Hof Sued 7", -1167.2575614f, 0.2570000f, -516.5827041f, 5.1403295f},
  {"FL Hannover 05/87-02", "ITW", "Reserve", "ITW|RTW", 1, "Hof Sued 8", -1165.2863212f, 0.2570000f, -512.2610479f, 5.1403295f},
};
static const unsigned SLOT_COUNT=sizeof(FLEET)/sizeof(FLEET[0]);

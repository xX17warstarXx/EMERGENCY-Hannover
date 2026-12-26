#pragma once
// Use exactly the same inline definitions as the SDK's Plugin.cpp.
// Never define our own boost::assertion_failed[_msg] in Bridge.cpp:
// Plugin.obj already instantiates the QSF versions.
#pragma push_macro("ERROR")
#ifdef ERROR
#undef ERROR
#endif
#include <qsf/base/error/BoostAssertHandler.h>
#pragma pop_macro("ERROR")

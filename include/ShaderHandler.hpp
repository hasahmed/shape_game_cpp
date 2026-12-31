#pragma once
#include <string>

namespace shapegame {
    class ShaderHandler {
    public:
        struct Sources {
            std::string vertex;
            std::string fragment;
        };

        static Sources loadDefaults();
    };
}

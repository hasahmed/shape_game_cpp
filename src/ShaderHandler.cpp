#include "ShaderHandler.hpp"
#include <filesystem>
#include <fstream>
#include <stdexcept>

#if defined(__APPLE__)
#include <mach-o/dyld.h>
#elif defined(_WIN32)
#include <windows.h>
#endif

namespace fs = std::filesystem;

namespace {
    fs::path executableDirectory() {
#if defined(__APPLE__)
        uint32_t size = 0;
        _NSGetExecutablePath(nullptr, &size);
        std::string path(size, '\0');
        if (_NSGetExecutablePath(path.data(), &size) == 0)
            return fs::canonical(path.c_str()).parent_path();
#elif defined(_WIN32)
        std::wstring path(32768, L'\0');
        const auto size = GetModuleFileNameW(nullptr, path.data(), static_cast<DWORD>(path.size()));
        if (size && size < path.size())
            return fs::path(path.substr(0, size)).parent_path();
#elif defined(__linux__)
        std::error_code error;
        const auto path = fs::read_symlink("/proc/self/exe", error);
        if (!error)
            return path.parent_path();
#endif
        return fs::current_path();
    }

    fs::path shaderDirectory() {
        const auto exe = executableDirectory();
        const auto packaged = exe / "shapegame" / "shaders";
        if (fs::is_directory(packaged))
            return packaged;
        // The Makefile builds examples into bin/ next to the source shaders/.
        if (exe.filename() == "bin")
            return exe.parent_path() / "shaders";
        return exe / "shaders";
    }

    std::string readShader(const fs::path& path) {
        std::ifstream file(path);
        std::string source;
        if (!std::getline(file, source, '\0') || source.empty())
            throw std::runtime_error("Cannot read shader: " + path.string());
        return source;
    }
}

shapegame::ShaderHandler::Sources shapegame::ShaderHandler::loadDefaults() {
    const auto directory = shaderDirectory();
    return {readShader(directory / "default.vert"), readShader(directory / "default.frag")};
}

// Optional diagnostic for the pinned LandSandBoat DoRoamTick. No gameplay writes.
#pragma once

#include <atomic>
#include <charconv>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <format>
#include <mutex>
#include <string>
#include <string_view>

namespace f1
{
class Sink
{
    std::atomic<unsigned> owner_{0};
    std::FILE* file_ = nullptr;
    unsigned count_ = 0;
    std::mutex mutex_;

public:
    Sink() noexcept
    {
        const char* id = std::getenv("F1_OWNER_ID");
        const char* path = std::getenv("F1_JSONL");
        if (!id || !path)
        {
            return;
        }
        const auto end = id + std::string_view(id).size();
        unsigned owner = 0;
        const auto result = std::from_chars(id, end, owner);
        if (result.ec != std::errc{} || result.ptr != end || !owner || !(file_ = std::fopen(path, "wx")))
        {
            std::fputs("F1 disabled: invalid owner or cannot create new trace\n", stderr);
            return;
        }
        if (std::getenv("CGS_F1_GOVERNED"))
        {
            std::setvbuf(file_, nullptr, _IOLBF, 0);
        }
        owner_ = owner;
    }

    ~Sink()
    {
        if (file_ && std::fclose(file_) != 0)
        {
            std::fputs("F1 trace incomplete: close failed\n", stderr);
        }
    }

    bool accepts(unsigned id) const noexcept { return id && owner_.load(std::memory_order_relaxed) == id; }

    template<class MakeLine>
    void write(MakeLine makeLine) noexcept
    {
        std::lock_guard lock(mutex_);
        if (!file_)
        {
            return;
        }
        try
        {
            const auto line = makeLine(++count_);
            if (std::fwrite(line.data(), 1, line.size(), file_) == line.size() &&
                (count_ % 16 != 0 || std::fflush(file_) == 0))
            {
                if (count_ < 4500)
                {
                    return;
                }
                std::fputs("F1 capture limit reached\n", stderr);
            }
            else
            {
                std::fputs("F1 trace incomplete: write failed\n", stderr);
            }
        }
        catch (...)
        {
            std::fputs("F1 trace incomplete: serialization failed\n", stderr);
        }
        if (std::fclose(file_) != 0)
        {
            std::fputs("F1 trace incomplete: close failed\n", stderr);
        }
        owner_ = 0;
        file_ = nullptr;
    }
};

inline Sink& sink()
{
    static Sink output;
    return output;
}

inline std::string quote(std::string_view name)
{
    std::string out = "\"";
    for (unsigned char c : name)
    {
        if (c < 32 || c == '"' || c == '\\' || c >= 127)
        {
            out += std::format("\\u{:04x}", c);
        }
        else
        {
            out += static_cast<char>(c);
        }
    }
    return out + '"';
}

inline std::string xyz(const position_t& p)
{
    if (!std::isfinite(p.x) || !std::isfinite(p.y) || !std::isfinite(p.z))
    {
        return "null";
    }
    return std::format("[{},{},{}]", p.x, p.y, p.z);
}

struct Sample
{
    const char* action = "hold";
    const char* valid = "null";
    const char* pathResult = "null";
    unsigned masterId = 0;
    unsigned followId = 0;
    std::string order;
    position_t masterPos{};
    position_t before{};
    position_t target{};
    position_t goal{};
    position_t oldDestination{};
    bool hadPath = false;
    bool enabled = false;

    Sample(const auto& master, const auto& trust, const auto& follow) noexcept
    : enabled(sink().accepts(master.id))
    {
        if (!enabled)
        {
            return;
        }
        try
        {
            masterId = master.id;
            followId = follow.id;
            masterPos = master.loc.p;
            for (const auto* member : master.PTrusts)
            {
                if (!order.empty())
                {
                    order += ',';
                }
                order += std::to_string(member->id);
            }
            before = trust.loc.p;
            target = follow.loc.p;
            goal = target;
            const auto& path = *trust.PAI->PathFind;
            hadPath = path.IsFollowingPath();
            if (hadPath)
            {
                oldDestination = path.GetDestination();
            }
        }
        catch (...)
        {
            enabled = false;
            std::fputs("F1 trace incomplete: roster snapshot failed\n", stderr);
        }
    }

    // Preserve the original short-circuit order and each return value.
    bool checked(bool result) noexcept
    {
        valid = result ? "true" : "false";
        return result;
    }

    bool requested(bool result) noexcept
    {
        pathResult = result ? "true" : "false";
        return result;
    }

    void finish(const auto& tick, const auto& trust, unsigned slot,
                float gap, float low, float high, float radius, float pathLimit, float warpLimit) const noexcept
    {
        if (!enabled)
        {
            return;
        }
        sink().write([&](unsigned seq) {
            using namespace std::chrono;
            const auto& path = *trust.PAI->PathFind;
            return std::format(
                R"({{"schema":"f1.roam.1","seq":{},"utc_ms":{},"tick_us":{},"zone":{},)"
                R"("master":{},"master_xyz":{},"order":[{}],"trust":{},"name":{},"slot":{},"follow":{},)"
                R"("before":{},"target":{},"after":{},"distance":{},"low":{},"high":{},"radius":{},)"
                R"("path_limit":{},"warp_limit":{},"action":"{}","goal":{},"valid":{},"path_result":{},)"
                R"("path_before":{},"path_after":{},"chunks_after":{}}})" "\n",
                seq, duration_cast<milliseconds>(system_clock::now().time_since_epoch()).count(),
                duration_cast<microseconds>(tick.time_since_epoch()).count(), static_cast<unsigned>(trust.getZone()),
                masterId, xyz(masterPos), order, trust.id, quote(trust.getName()), slot, followId,
                xyz(before), xyz(target), xyz(trust.loc.p), std::isfinite(gap) ? std::format("{}", gap) : "null",
                low, high, radius, pathLimit, warpLimit, action,
                std::string_view(action) == "hold" || std::string_view(action) == "clear" ? "null" : xyz(goal),
                valid, pathResult, hadPath ? xyz(oldDestination) : "null",
                path.IsFollowingPath() ? xyz(path.GetDestination()) : "null", path.ChunkCount());
        });
    }
};
} // namespace f1

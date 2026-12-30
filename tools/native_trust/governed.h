// F1 only. This header is compiled into the pinned Trust controller translation unit.
#pragma once

#include "f1_trace.h"
#include "map/navmesh/navmesh.h"
#include "map/zone.h"
#include "data/enums/spell.h"
#include <numbers>

namespace cgs
{
#include "layouts.inc"

inline int priority(const CTrustEntity& trust)
{
    // Pinned Trust spell IDs. Unknown roles retain summon order between the two.
    switch (trust.trustID())
    {
        case static_cast<uint32>(xi::Spell::Naji): return 0; // Naji
        case static_cast<uint32>(xi::Spell::Kupipi): return 2; // Kupipi
        default:  return 1;
    }
}

inline bool finitePose(const position_t& p)
{
    return std::isfinite(p.x) && std::isfinite(p.y) && std::isfinite(p.z);
}

inline bool roam(CCharEntity& master, CTrustEntity& trust, timer::time_point tick)
{
    // A false result delegates the entire original spacing decision to native AI.
    static const bool enabled = std::getenv("CGS_F1_GOVERNED") &&
                                std::string_view(std::getenv("CGS_F1_GOVERNED")) == "1";
    if (!enabled || master.id != 1001 || master.getZone() != xi::ZoneId::WestRonfaure)
    {
        return false;
    }
    const unsigned code = master.GetLocalVar("CGSFormation");
    const unsigned mode = code / 10;
    const unsigned gap = code % 10;
    const auto& roster = master.PTrusts;
    const auto count = roster.size();
    if (!mode || mode > std::size(layouts) || gap < 2 || gap > 5 ||
        !count || count > 5 || master.PAI->IsEngaged() || trust.PAI->IsEngaged())
    {
        return false;
    }

    unsigned slot = 0;
    bool found = false;
    for (auto* member : roster)
    {
        if (!member || member->PMaster != &master || member->released() || member->isDead() ||
            member->loc.zone != master.loc.zone || !finitePose(member->loc.p))
        {
            return true; // No valid batch during roster turnover.
        }
        if (member == &trust)
        {
            found = true;
            continue;
        }
        const int rank = mode == 6 ? priority(*member) - priority(trust) : 0;
        slot += rank < 0 || (rank == 0 && !found);
    }
    const auto center = master.loc.p;
    if (!found || !finitePose(center) || !master.loc.zone || !trust.PAI->PathFind)
    {
        return true;
    }
    const auto before = trust.loc.p;
    const auto offset = layouts[mode - 1][count - 1][slot];
    const float angle = -std::numbers::pi_v<float> * center.rotation / 128.f;
    auto goal = center;
    goal.x += gap * (offset.forward * std::cos(angle) - offset.lateral * std::sin(angle));
    goal.z += gap * (offset.forward * std::sin(angle) + offset.lateral * std::cos(angle));
    auto& path = *trust.PAI->PathFind;
    auto finish = [&](const char* action) {
        if (f1::sink().accepts(master.id))
        {
            f1::sink().write([&](unsigned seq) {
                using namespace std::chrono;
                std::string order;
                for (const auto* member : roster)
                {
                    if (!order.empty()) order += ',';
                    order += std::to_string(member->id);
                }
                return std::format(
                    R"({{"schema":"cgs.roam.1","seq":{},"utc_ms":{},"tick_us":{},"zone":100,)"
                    R"("master":{},"master_xyz":{},"rotation":{},"order":[{}],"trust":{},"name":{},)"
                    R"("code":{},"slot":{},"goal":{},"before":{},"after":{},"action":"{}"}})" "\n",
                    seq, duration_cast<milliseconds>(system_clock::now().time_since_epoch()).count(),
                    duration_cast<microseconds>(tick.time_since_epoch()).count(), master.id, f1::xyz(center),
                    unsigned(center.rotation), order, trust.id, f1::quote(trust.getName()), code, slot,
                    f1::xyz(goal), f1::xyz(before), f1::xyz(trust.loc.p), action);
            });
        }
        return true;
    };

    if (master.isLinkDead || master.isDead() || master.isNpcLocked() ||
        !master.PAI->IsRoaming() || !master.PAI->IsStateStackEmpty() ||
        !trust.PAI->IsRoaming() || !trust.PAI->CanFollowPath() ||
        trust.PAI->IsCurrentState<CMagicState>() || trust.PAI->IsCurrentState<CRangeState>() ||
        !trust.GetSpeed() || path.IsFollowingScriptedPath() || path.IsPatrolling())
    {
        return finish("protected");
    }
    if (distance(before, center) > CTrustController::WarpDistance || path.IsFollowingPath())
    {
        // Let native AI handle lost followers and pre-existing native routes.
        return false;
    }
    if (distance(before, goal, true) <= 0.25f)
    {
        return finish("hold");
    }
    auto* mesh = master.loc.zone->navMesh();
    if (!mesh || !path.ValidPosition(goal))
    {
        return finish("blocked");
    }
    // Use the exact complete route that was checked. No endpoint substitution,
    // extra PathAround radius, direct stepping or formation warp.
    auto route = mesh->findPath(before, goal, trust.modelHitboxSize * 0.5f, AvoidLinks{ true });
    if (!route || route->isPartial || route->points.empty() || route->points.size() > 50)
    {
        return finish("no_route");
    }
    const auto end = route->points.back().position;
    if (!finitePose(end) || distance(end, goal, true) > 0.2f || std::abs(end.y - goal.y) > 3.f)
    {
        return finish("endpoint");
    }
    path.PathThrough(std::move(route->points), PATHFLAG_RUN);
    const bool accepted = path.IsPathDirect() && distance(path.GetDestination(), end) < 0.01f;
    if (accepted)
    {
        path.FollowPath(tick);
    }
    // A grant lasts one synchronous native step only. Never retain a stale
    // destination across a switch, turn, release, cast or combat tick.
    if (path.IsFollowingPath() && !path.IsFollowingScriptedPath() &&
        distance(path.GetDestination(), end) < 0.01f)
    {
        path.Clear();
    }
    return finish(accepted ? "follow" : "rejected");
}
} // namespace cgs

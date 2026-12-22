// Isolated link test for the real controller object. No map application or DB.
#include "common/settings.h"
#include "map/ai/ai_container.h"
#include "map/ai/controllers/trust_controller.h"
#include "map/ai/helpers/pathfind/path_owner.h"
#include "map/ai/helpers/pathfind/pathfind.h"
#include "map/entities/char_entity.h"
#include "map/entities/trust_entity.h"
#include "map/map_constants.h"
#include "map/navmesh/navmesh.h"
#include <asio/co_spawn.hpp>
#include <asio/io_context.hpp>
#include <asio/use_future.hpp>
#include <cstdlib>
#include <iostream>

namespace
{
// Adapt the pinned flat mesh and test owner to reference the entity's position.
#include "fixture.inc"

void initialize(CTrustEntity& trust, unsigned id, NavMesh& mesh)
{
    trust.id = id;
    trust.name = "Synthetic" + std::to_string(id);
    trust.status = xi::Status::Normal;
    trust.health.hp = 1;
    trust.PAI->PathFind = std::make_unique<CPathFind>(std::make_unique<StubOwner>(trust.loc.p, mesh));
}
}

int main(int argc, char**)
{
    // Constructor dependencies from settings/default/map.lua.
    settings::set("map.ENMITY_CAP", 30000.0);
    settings::set("map.BASE_SPEED", 50.0);
    settings::set("map.ANIMATION_SPEED_DIVISOR", 1.0);
    // A process-lifetime fixture avoids CCharEntity's DB-writing destructor.
    auto* master = new CCharEntity();
    master->id = 7;
    master->status = xi::Status::Normal;
    master->health.hp = 1;
    master->updateCharVarCache("TrustEngageType", 0);

    FlatNavMesh mesh;
    CTrustEntity first(master, 1, IsPassiveTrust::No);
    CTrustEntity next(master, 2, IsPassiveTrust::No);
    initialize(first, 11, mesh);
    initialize(next, 12, mesh);
    master->PTrusts = { &first, &next };

    asio::io_context io;
    auto tick = timer::now();
    auto run = [&](CTrustEntity& trust, float x, float y = 0, float z = 0) {
        trust.loc.p = position_t(x, y, z, 0, 0);
        tick += kLogicUpdateInterval;
        io.restart();
        auto done = asio::co_spawn(io, trust.PAI->GetController()->Tick(tick), asio::use_future);
        io.run();
        done.get();

        const auto& p = trust.loc.p;
        const auto& path = *trust.PAI->PathFind;
        std::cout << std::hexfloat << trust.id << ' ' << p.x << ' ' << p.y << ' ' << p.z
                  << ' ' << unsigned(p.rotation) << ' ' << p.moving << ' ' << path.IsFollowingPath()
                  << ' ' << path.ChunkCount();
        if (path.IsFollowingPath())
        {
            const auto& dest = path.GetDestination();
            std::cout << ' ' << dest.x << ' ' << dest.y << ' ' << dest.z;
        }
        std::cout << '\n';
    };

    if (argc > 1)
    {
        for (int i = 0; i < 4501; ++i)
        {
            run(first, 2);
        }
    }
    else
    {
        for (float gap : { 0.5f, 1.f, 2.f, 4.f, 9.f, 30.f, 31.f })
        {
            run(first, gap);
        }
        first.loc.p = position_t(5, 0, 0, 0, 0);
        run(next, 5, 0, 1);
        run(next, 5, 0, 1.5f);
        run(next, 5, 0, 3.5f);
        run(next, 5, 2.5f, 3.5f);
        master->PTrusts = { &next };
        run(next, 1.5f);
    }
    master->PTrusts.clear();
}

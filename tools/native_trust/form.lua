-- Loaded only by the isolated CGS map. No persistent variables or GM privileges.
---@type TCommand
local commandObj = {}
commandObj.cmdprops = { permission = 0, parameters = 'sss' }

-- Tens digit selects the compiled layout. Units digit is spacing in yalms.
local defaults =
{
    file    = 13,
    columns = 23,
    arc     = 33,
    close   = 42,
    spread  = 55,
    roles   = 63,
}

commandObj.onTrigger = function(player, mode, gap, extra)
    if player:getID() ~= 1001 or player:getZoneID() ~= xi.zone.WEST_RONFAURE then
        return
    end

    if mode == 'native' and not gap then
        player:setLocalVar('CGSFormation', 0)
        player:printToPlayer('CGS: native positioning requested.')
        return
    end

    local code = defaults[mode]
    if not code or extra or (gap and not string.match(gap, '^[2-5]$')) then
        player:printToPlayer('!form file|columns|arc|close|spread|roles [2-5] or !form native')
        return
    end

    local spacing = tonumber(gap) or code % 10
    player:setLocalVar('CGSFormation', code - code % 10 + spacing)
    player:printToPlayer(string.format('CGS: requested %s, %d yalms.', mode, spacing))
end

return commandObj

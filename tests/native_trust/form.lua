-- Run with luajit from the CGS root. Exercise the same command mounted in F1.
xi = { zone = { WEST_RONFAURE = 100 } }
local command = dofile('tools/native_trust/form.lua')
local player = { zone = 100, id = 1001, code = 0 }
function player:getID() return self.id end
function player:getZoneID() return self.zone end
function player:printToPlayer(text) self.message = text end
function player:setLocalVar(key, value)
    assert(key == 'CGSFormation')
    self.code = value
end

local function check(expected, ...)
    command.onTrigger(player, ...)
    assert(player.code == expected, player.message)
end

for name, code in pairs({ file=13, columns=23, arc=33, close=42, spread=55, roles=63 }) do
    check(code, name)
    for gap = 2, 5 do
        check(code - code % 10 + gap, name, tostring(gap))
    end
end
check(24, 'columns', '4')
check(24)
check(24, 'unknown')
check(24, 'native', '3')
check(24, 'roles', '2', 'extra')
for _, gap in ipairs({ '0', '1', '6', '-1', '2.5', '2x', 'NaN' }) do
    check(24, 'file', gap)
end
player.id = 1002
check(24, 'roles')
player.id = 1001
player.zone = 101
check(24, 'close')
player.zone = 100
check(0, 'native')

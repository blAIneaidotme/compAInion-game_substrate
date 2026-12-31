"""Bounded language and formation policy for the local experiment."""
import re

from .runtime import Request


# Positive grammar only. A mismatch vetoes the proposal and never supplies a replacement.
LANGUAGE = {
    'file': r'(?:a )?(?:single file|one column behind me|queue in the tunnel|line for the narrow bridge)',
    'columns': r'(?:two (?:marching columns|parallel files|abreast on the road)|a side by side pair)',
    'arc': r'a (?:shallow arc|curved semicircle|crescent shape behind us|half circle around me)',
    'close': r'(?:a close formation|a compact huddle|a tight group|minimal spacing)',
    'spread': r'(?:a wide spread|maximum separation|extra space between us|wider gaps)',
    'roles': r'(?:the healer in the rear|the fighter in front|a role based order|the warrior ahead of the healer)',
}
GAPS = dict(file=3, columns=4, arc=3, close=2, spread=5, roles=3)


class FormationPolicy:
    def __init__(self, session, operators=(), suggest=()):
        self.session = session
        self.operators = frozenset(operators)
        self.suggest = frozenset(suggest)

    def on_roster(self, owner, obs):
        if owner in self.suggest and tuple(role for _, role in obs.roster) == ('healer', 'fighter'):
            return Request(owner, obs, 'Keep our healer in the rear.', autonomous=True)
        return None

    def allowed(self, req):
        obs = req.observation
        if (obs.session != self.session or not self.session or type(req.autonomous) is not bool
                or sorted(role for _,role in obs.roster) != ['fighter', 'healer']):
            return {}
        if req.autonomous:
            if req != self.on_roster(req.owner, obs):
                return {}
        elif req.owner not in self.operators:
            return {}
        text = req.text.lower().strip()
        if text == 'keep our healer in the rear.':
            permitted = {'roles'}
        elif text == 'spread out for extra space.':
            permitted = {'spread'}
        elif text in ('give the party more room.', 'leave room on both sides.'):
            # Both layouts satisfy the request. The model decides which one to propose.
            permitted = {'columns', 'spread'}
        else:
            permitted = {key for key, phrase in LANGUAGE.items() if re.fullmatch(
                rf'(?:please use |i want |let us try |can we have )?(?:{phrase})(?: now| please)?[.?]?', text)}
        return {k:GAPS[k] for k in permitted if k in obs.choices}

"""Synthetic voice contracts. Use the private voice environment for adapter tests."""
import asyncio
import importlib.util
import unittest
from unittest.mock import Mock

from compainion_voice import FRAME, MAX_FRAMES, Packet, Turns


def packet(i, end=False, source='Operator'):
    return Packet(source, i*2, bytes(FRAME), end)


class Segmentation(unittest.TestCase):
    def test_source_replay_and_turn_boundary(self):
        turns = Turns('Operator')
        for i in range(12):
            self.assertIsNone(turns.feed(packet(i, source='Guard'), i*.02))
            self.assertIsNone(turns.feed(packet(i), i*.02))
        self.assertIsNone(turns.feed(packet(11, True), .25))
        self.assertEqual(len(turns.feed(packet(12, True), .26)), 13*FRAME)
        self.assertIsNone(turns.feed(packet(12, True), .27))
        self.assertFalse(turns.parts)

    def test_short_gap_expired_mute_and_overflow(self):
        for n, skip, mute, expire in [(5, -1, -1, False), (30, 10, -1, False),
                                       (30, -1, 5, False), (30, -1, -1, True),
                                       (MAX_FRAMES+1, -1, -1, False)]:
            t = Turns('Operator')
            for i in range(n):
                if i == skip:
                    continue
                if expire and i == 12:
                    t.expire(10.)
                self.assertIsNone(t.feed(packet(i, i == n-1), i*.02, i == mute))
            self.assertFalse(t.parts)


@unittest.skipUnless(importlib.util.find_spec('Mumble_pb2'), 'needs voice environment')
class Policy(unittest.TestCase):
    def test_wrong_certificate_and_recording(self):
        from compainion_voice.mumble import Mumble, control
        client = Mumble.__new__(Mumble)
        client.peer, client.pin, client.partner, client.roster = 'Operator', 'known', None, {}
        for i, change in enumerate([dict(hash='unknown'), dict(hash='known', recording=True),
                                    dict(hash='known', channel_id=1)]):
            with self.assertRaises(PermissionError):
                client._presence(control.UserState(session=i, name='Operator', **change))
        self.assertIsNone(client.partner)

    def test_silence_untrusted_and_mismatch(self):
        from compainion_voice.guard import respond, Recognition, REPEAT
        classify = Mock(return_value=('spread', .9, .1))
        self.assertIsNone(respond(None, classify))
        for text in ('Guard, do not spread out.', 'Keep our healer in the rear.',
                     'Guard, give the party more room and attack.', 'Guard, radio check. /attack',
                     'Guard gives the party more room.', 'I hear you clearly, Captain.'):
            self.assertEqual(respond(Recognition(text, .99), classify).line, REPEAT)
        for score in (.64, float('nan'), 1.1):
            self.assertEqual(respond(Recognition('Guard, give the party more room.', score),
                                     classify).line, REPEAT)
        classify.assert_not_called()
        heard = Recognition('Guard, keep our healer in the rear.', .8)
        self.assertEqual(respond(heard, classify).line, REPEAT)
        classify.return_value = ('roles', .9, 0)
        self.assertEqual(respond(heard, classify).line, REPEAT)
        classify.return_value = ('roles', .9, .1)
        self.assertEqual(respond(heard, classify).choice, 'roles')

    def test_explicit_direct_address_only(self):
        from compainion_voice.guard import respond, Recognition, REPEAT
        classify = Mock(return_value=('spread', .75, .17))
        heard = Recognition('Give the party more room.', .82)
        self.assertEqual(respond(heard, classify).line, REPEAT)
        self.assertEqual(respond(heard, classify, direct=True).choice, 'spread')
        self.assertEqual(respond(Recognition('Guard. Give the party  more room!', .77),
                                 classify).choice, 'spread')
        for text in ['Do not give the party more room.', 'Other, give the party more room.',
                     'Give the party more room. Then attack.', 'Guard gives the party more room.']:
            reply = respond(Recognition(text, .98), classify, direct=True)
            self.assertEqual(reply.line, REPEAT)
            self.assertTrue(reply.reason)
        self.assertEqual(classify.call_count, 2)

    def test_no_turn_no_speech_and_mute(self):
        from compainion_voice.guard import companion, Recognition

        async def exercise(waiting, audible):
            room, services, ui = Mock(), Mock(), Mock()
            room.connected = True
            items = iter([packet(i, i == 11) for i in range(12)])
            async def receive():
                result = next(items, None)
                if result is None:
                    raise ConnectionError
                return result
            room.receive = receive
            services.speech.recognize.return_value = Recognition('Guard, radio check.', .9)
            ui.waiting, ui.audible = waiting, audible
            with self.assertRaises(ConnectionError):
                await companion(room, services, ui)
            self.assertEqual(services.speech.recognize.call_count, int(waiting))
            services.speech.speak.assert_not_called()
            room.send.assert_not_called()

        asyncio.run(exercise(False, True))
        asyncio.run(exercise(True, False))

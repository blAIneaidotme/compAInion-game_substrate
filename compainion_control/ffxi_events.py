"""Small protocol helpers for serialized FFXI event interactions.

Packet layouts are pinned to the LandSandBoat client handlers used by this
repository. These helpers construct requests only; the map event loop remains
the sole owner of transmission and server replies.
"""
from dataclasses import dataclass
import struct


EVENT_START_KINDS = (0x32, 0x34)
EVENT_PENDING_NUM = 0x5c
EVENT_CONTROL = 0x52
EVENT_UPDATE_PENDING = 1
EVENT_END = 0
EVENT_RECV_PENDING = 1
EVENT_REPEAT_FLAG = 0x80000000


def talk_packet(seq, target_index):
    """Build client 0x01A ACTION/Talk; LandSandBoat resolves Talk by index."""
    return struct.pack("<BBHIHH16x", 0x1a, 14, seq, 0, target_index, 0)


def event_end_packet(seq, unique_id, target_index, mode, event_num,
                     event_id, option):
    """Build client 0x05B EVENTEND for update-pending or event finish."""
    return struct.pack("<BBHIIHHHH", 0x5b, 10, seq, unique_id, option,
                       target_index, mode, event_num, event_id)


def event_identity(kind, body):
    """Return (entity unique ID, target index, zone/event number, event ID)."""
    if kind == 0x32 and len(body) >= 12:
        unique_id, target_index, event_num, event_id = struct.unpack_from(
            "<IHHH", body)
    elif kind == 0x34 and len(body) >= 44:
        unique_id, = struct.unpack_from("<I", body)
        target_index, event_num, event_id = struct.unpack_from("<HHH", body, 36)
    else:
        return None
    return unique_id, target_index, event_num, event_id


@dataclass
class EventInteraction:
    """One request/response event interaction, driven by the owner loop.

    Phases are deliberately explicit. A request does not advance the flow
    until the corresponding server event or pending-number response arrives.
    """

    target_index: int
    option: int
    repeat_regime: bool
    page_number: int | None = None
    phase: str = "await_start"
    unique_id: int | None = None
    event_num: int | None = None
    event_id: int | None = None
    cancelled: bool = False

    def observe(self, kind, body):
        if self.phase == "await_start" and kind in EVENT_START_KINDS:
            identity = event_identity(kind, body)
            if identity is None or identity[1] != self.target_index:
                return False
            self.unique_id, _, self.event_num, self.event_id = identity
            if self.page_number is not None:
                # Fields of Valor sends arg2 in event parameter slot 1; its
                # bits hide page numbers that do not exist in this zone.
                if kind != 0x34 or len(body) < 12:
                    self.cancelled = True
                    self.phase = "send_cancel"
                    return False
                page_mask, = struct.unpack_from("<I", body, 8)
                if page_mask & (1 << self.page_number):
                    self.cancelled = True
                    self.phase = "send_cancel"
                    return False
            self.phase = "send_update"
            return False

        if self.phase == "await_update" and kind == EVENT_PENDING_NUM and len(body) >= 32:
            self.phase = "send_finish"
            return False

        if self.phase == "await_finish" and kind == EVENT_CONTROL and len(body) >= 4:
            mode, = struct.unpack_from("<I", body)
            if mode & 0xff == EVENT_RECV_PENDING:
                self.phase = "complete"
                return True
        return False

    def next_packet(self, seq):
        if self.phase == "send_cancel":
            self.phase = "await_finish"
            return event_end_packet(seq, self.unique_id, self.target_index,
                                    EVENT_END, self.event_num,
                                    self.event_id, 0)
        if self.phase == "send_update":
            self.phase = "await_update"
            return event_end_packet(seq, self.unique_id, self.target_index,
                                    EVENT_UPDATE_PENDING, self.event_num,
                                    self.event_id, self.option)
        if self.phase == "send_finish":
            self.phase = "await_finish"
            option = self.option | (EVENT_REPEAT_FLAG if self.repeat_regime else 0)
            return event_end_packet(seq, self.unique_id, self.target_index,
                                    EVENT_END, self.event_num,
                                    self.event_id, option)
        return None

"""Shared CPU speech services. Accept only local paths and ephemeral PCM."""
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess

import numpy as np
import onnxruntime as ort
from piper_tts import PiperVoice
from piper_tts.config import PiperConfig
from pywhispercpp.model import Model

from . import FRAME, MAX_FRAMES, RATE


@dataclass(frozen=True)
class Recognition:
    text: str
    confidence: float


def convert(pcm, source, target):
    if not pcm or len(pcm) > 2*source*10:
        raise ValueError('audio duration')
    return subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-threads', '1',
                           '-f', 's16le', '-ar', str(source), '-ac', '1', '-i', 'pipe:0',
                           '-ar', str(target), '-f', 's16le', 'pipe:1'],
                          check=True, timeout=4, input=pcm, capture_output=True).stdout


async def frames(pcm):
    if not pcm or len(pcm) > (MAX_FRAMES-1)*FRAME:
        raise ValueError('turn duration')
    for i in range(0, len(pcm), FRAME):
        yield pcm[i:i+FRAME].ljust(FRAME, b'\0')


def reserve():
    free = int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])
    if free < 4096*1024:
        raise MemoryError('host reserve')


class Speech:
    def __init__(self, models, size='base'):
        reserve()
        if size not in ('tiny', 'base', 'small'):
            raise ValueError('unexpected ASR model')
        whisper = (models / f'audio/speech/whisper/ggml-{size}.bin').resolve(strict=True)
        voice = models / 'audio/tts/piper/en_US-lessac-medium.onnx'
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        options.add_session_config_entry('session.intra_op.allow_spinning', '0')

        def load(path):
            return ort.InferenceSession(str(path), options, providers=['CPUExecutionProvider'])

        self.vad = load(models / 'onnx/silero-vad/silero_vad.onnx')
        self.voice = PiperVoice(session=load(voice), config=PiperConfig.from_dict(
            json.loads(voice.with_suffix('.onnx.json').read_text())))
        self.asr = Model(str(whisper), n_threads=2, language='en', no_context=True,
                         context_params={'use_gpu': False}, print_progress=False,
                         print_realtime=False, redirect_whispercpp_logs_to=None)

    def speak(self, text):
        reserve()
        if not text or len(text) > 140 or not text.isascii():
            raise ValueError('unexpected utterance')
        pcm = b''.join(c.audio_int16_bytes for c in self.voice.synthesize(text))
        return convert(pcm, self.voice.config.sample_rate, RATE)

    def voiced(self, audio):
        state = np.zeros((2, 1, 128), np.float32)
        padded = np.pad(audio, (64, 0))
        consecutive = 0
        for i in range(0, len(audio)-511, 512):
            probability, state = self.vad.run(None, dict(input=padded[None, i:i+576],
                                                       state=state, sr=np.array(16000, np.int64)))
            consecutive = consecutive+1 if probability.item() >= .5 else 0
            if consecutive >= 4:
                return True
        return False

    def recognize(self, pcm):
        reserve()
        if not 10*FRAME <= len(pcm) <= MAX_FRAMES*FRAME:
            return None
        audio = np.frombuffer(convert(pcm, RATE, 16000), '<i2').astype(np.float32) / 32768.
        if not self.voiced(audio):
            return None
        # PTT already provides turn boundaries. Generated timestamps distort the
        # segment probability, especially on short requests with trailing silence.
        segments = self.asr.transcribe(np.pad(audio, (3200, 6400)), no_timestamps=True,
                                       extract_probability=True)
        if not segments:
            return None
        return Recognition(' '.join(s.text for s in segments), min(s.probability for s in segments))

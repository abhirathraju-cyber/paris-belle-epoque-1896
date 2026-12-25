"""Takes the empty padding (about 3 kB) out of an m4a that afconvert wrote, and moves the chunk table to match."""
import struct
def slim(path):
    b = open(path, 'rb').read(); i = 0; out = []; gone = 0; at = None
    while i < len(b):
        n, t = struct.unpack('>I4s', b[i:i + 8])
        if t == b'free' and at is None: gone += n
        else:
            if t == b'mdat': at = i
            out.append(bytearray(b[i:i + n]))
        i += n
    moov = next(o for o in out if o[4:8] == b'moov'); k = moov.find(b'stco'); assert k > 0 and moov.find(b'co64') < 0; c = struct.unpack('>I', moov[k + 8:k + 12])[0]
    for j in range(c): p = k + 12 + 4 * j; moov[p:p + 4] = struct.pack('>I', struct.unpack('>I', moov[p:p + 4])[0] - gone)
    open(path, 'wb').write(b''.join(out)); return gone
def adts(path):
    """The same AAC frames without the m4a around them (.aac): 700 bytes less for each short line. What the encoder puts in front (2112 samples) is no longer marked: src/sound skips it."""
    b = open(path, 'rb').read(); s = b.find(b'stsz'); one, n = struct.unpack('>II', b[s + 8:s + 16]); size = [one] * n if one else struct.unpack(f'>{n}I', b[s + 16:s + 16 + 4 * n]); at = b.find(b'mdat') + 4; out = bytearray()
    for k in size: L = k + 7; out += bytes([0xFF, 0xF1, 0x40 | 8 << 2, 0x40 | L >> 11, L >> 3 & 255, (L & 7) << 5 | 0x1F, 0xFC]) + b[at:at + k]; at += k          # LC, 16 kHz, mono
    q = path[:-4] + '.aac'; open(q, 'wb').write(out); return q

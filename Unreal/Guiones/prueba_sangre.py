import json, struct, sys
d = open('../Content/Datos/vivo.bin', 'rb').read(); m = struct.unpack('<I', d[:4])[0]; S = json.loads(d[4:4 + m]); B = d[4 + m:]; a = lambda k: B[S['ar'][k][0]:S['ar'][k][0] + 4 * S['ar'][k][1]]
o = struct.pack('<i', S['n']) + a('r') + a('l') + a('g') + a('p') + a('reg') + struct.pack('<i', S['ar']['rle'][1]) + a('rle') + struct.pack('<3i', *S['hn']) + b''.join(struct.pack('<3d', *S[k]) for k in ('lo', 'cvi', 'cvd', 'sa')) + struct.pack('<8i', *S['nodos'].values()) + a('terr'); open(sys.argv[1], 'wb').write(o); print(list(S['nodos']))

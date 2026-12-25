"""Who the scanned people are: clips that look right, and colourings as factors on the made colour of each piece (up to 4)."""
G = lambda a, b=None, c=None: [a, a if b is None else b, a if c is None else c]
PEOPLE = {
    'carter': dict(iron=[('hat', .010, 1.615, -.095, .050)], tuck=(1.590, .012, .016), landmarks=dict(x=-.006, eye=1.561, tip=(1.531, -.100), base=1.515, mouth=1.494, chin=1.453, half=.032, back=.012),
        face=dict(nose_w=-.12, nose_p=.14, nose_l=.12, nose_d=.35, hump=.30, jaw=-.13, chin_f=.12, chin_l=.10, cheek=.05, hollow=.16, brow_f=.14, brow_y=-.08, eyes=-.05, lids=.10, ear=.15, long=.06), clips=['idle_a', 'idle_b', 'talk', 'stand_hip', 'walk_man', 'walk_man_b', 'stroll', 'walk_old', 'sit_idle', 'push_cart'], dyes=[
        ('as made', {}),
        ('brown jersey', {'sleeve': [1.25, .82, .52], 'jersey': [1.25, .82, .52], 'waistcoat': [.92, 1.02, 1.22], 'sash': [.42, .95, 1.25], 'leg': [.72, .84, 1.05], 'kerchief': [2.1, .80, .5], 'hat': [1.35, 1.12, .86]}),
        ('grey jersey, corduroy', {'sleeve': [1.75, 1.6, 1.32], 'jersey': [1.75, 1.6, 1.32], 'waistcoat': [1.25, 1.06, .84], 'leg': [.95, .84, .70], 'kerchief': [1.5, 1.15, .72], 'sash': [.40, .80, .85], 'hat': [.80, .84, .92]})]),
    'stallholder': dict(landmarks=dict(x=.061, eye=1.539, tip=(1.506, -.156), base=1.490, mouth=1.468, chin=1.426, half=.031, back=-.02),
        face=dict(nose_w=.16, nose_p=-.04, nose_l=-.02, nose_d=-.10, hump=.10, jaw=.14, chin_f=.06, chin_l=-.08, cheek=.14, hollow=-.16, brow_f=-.05, brow_y=.05, eyes=.06, lids=.08, lip=.12, mouth=.05), clips=['idle_a', 'idle_b', 'idle_c', 'talk', 'stand_hip', 'stand_folded', 'walk_woman', 'walk_woman_b', 'sit_idle', 'sit_talk'], dyes=[
        ('as made', {}),
        ('blue apron', {'apron': [.28, .38, .56], 'scarf': [.62, 1.35, 1.75], 'scarfends': [.62, 1.35, 1.75], 'shawl': [1.30, 1.0, .80], 'blouse': [1.18, 1.10, .92], 'sleeve': [1.18, 1.10, .92], 'skirt': [1.5, 1.15, .85]}),
        ('widow', {'apron': [.62, .62, .62], 'scarf': [.42, .85, .95], 'scarfends': [.42, .85, .95], 'shawl': [.75, .75, .80], 'blouse': [.42, .40, .40], 'sleeve': [.42, .40, .40], 'skirt': [.95, .85, .78]})]),
    'grandmother': dict(mirror=('hand_r', 'hand_l'), iron=[('head', .107, 1.588, -.285, .036), ('head', .150, 1.583, -.255, .030), ('head', .064, 1.583, -.255, .030)], landmarks=dict(x=.107, eye=1.537, tip=(1.499, -.312), base=1.488, mouth=1.465, chin=1.432, half=.031, back=-.18),
        face=dict(nose_w=.14, nose_p=-.16, nose_l=.08, nose_d=.12, hump=-.15, jaw=.12, chin_f=.12, chin_l=.05, cheek=.12, hollow=-.10, brow_f=-.05, eyes=.05, lids=.08, lip=.10, mouth=.08), clips=['idle_a', 'idle_b', 'idle_c', 'talk', 'stand_hip', 'stand_folded', 'walk_woman', 'walk_woman_b', 'walk_old', 'sit_idle', 'sit_talk'], dyes=[
        ('as made', {}),
        ('brown, grey apron', {'bodice': [1.7, 1.25, .85], 'sleeve': [1.7, 1.25, .85], 'collar': [1.5, 1.2, .9], 'shawl': [.62, .86, .92], 'skirt': [1.35, 1.15, .95], 'apron': [1.55, 1.20, .84]}),
        ('mourning', {'shawl': [.52, .62, .62], 'apron': [.50, .40, .30], 'hair': [1.25, 1.27, 1.30], 'bun': [1.25, 1.27, 1.30]})]),
    'oldman': dict(mirror=('hand_r', 'hand_l'), landmarks=dict(x=-.083, eye=1.649, tip=(1.622, -.230), base=1.610, mouth=1.583, chin=1.536, half=.031, back=-.095),
        face=dict(nose_w=-.14, nose_p=.10, nose_l=.10, nose_d=.10, hump=.12, jaw=-.08, chin_f=.12, chin_l=.12, cheek=.10, hollow=.14, brow_f=.08, eyes=-.04, lids=.08, lip=-.08, long=.04), clips=['idle_a', 'talk', 'walk_man', 'walk_man_b', 'walk_old', 'push_cart'], dyes=[
        ('as made', {}),
        ('grey blouse', {'blouse': [1.45, 1.24, .92], 'sleeve': [1.45, 1.24, .92], 'kerchief': [.45, 1.05, 1.7], 'leg': [.75, .85, 1.05]}),
        ('dark blouse', {'blouse': [.50, .47, .46], 'sleeve': [.50, .47, .46], 'leg': [1.7, 1.45, 1.15], 'hat': [1.6, 1.5, 1.3]})]),
    'labourer': dict(mirror=('hand_r', 'hand_l'), landmarks=dict(x=.042, eye=1.663, tip=(1.631, -.182), base=1.617, mouth=1.589, chin=1.547, half=.036, back=-.055),
        face=dict(nose_w=-.20, nose_p=.14, nose_l=.06, hump=.18, jaw=-.12, chin_f=.16, chin_l=.06, cheek=-.06, hollow=.14, brow_f=.10, eyes=-.05, lids=.04, lip=-.18, mouth=-.08, skull=-.03), clips=['idle_a', 'idle_b', 'talk', 'stand_hip', 'walk_man', 'walk_man_b', 'stroll', 'sit_idle', 'push_cart'], dyes=[
        ('as made', {}),
        ('blue shirt', {'shirt': [.42, .52, .78], 'sleeve': [.42, .52, .78], 'sash': [2.6, .62, .40], 'leg': [.62, .78, 1.05], 'legtop': [.62, .78, 1.05], 'hat': [.55, .62, .75], 'peak': [.55, .62, .75]}),
        ('grey shirt', {'shirt': [.62, .62, .62], 'sleeve': [.62, .62, .62], 'sash': [1.5, 1.15, .72], 'leg': [1.25, 1.35, 1.55], 'legtop': [1.25, 1.35, 1.55], 'hat': [.75, .9, 1.1], 'peak': [.75, .9, 1.1]})]),
    'midinette': dict(patch=['skirt'], mirror=('hand_l', 'hand_r'), landmarks=dict(x=.089, eye=1.595, tip=(1.559, -.182), base=1.548, mouth=1.529, chin=1.489, half=.030, back=-.055),
        face=dict(nose_w=.10, nose_p=-.10, nose_l=-.10, nose_d=-.04, hump=-.10, jaw=.08, chin_f=-.08, chin_l=-.08, cheek=.05, brow_f=-.05, eyes=.03, lids=.04, lip=.06), clips=['idle_a', 'idle_c', 'talk', 'stand_hip', 'walk_woman', 'walk_woman_b', 'sit_idle', 'sit_talk'], dyes=[
        ('as made', {}),
        ('blue blouse', {'blouse': [.40, .50, .70], 'sleeve': [.40, .50, .70], 'collar': [.40, .50, .70], 'skirt': [1.75, 1.35, .80], 'yoke': [1.75, 1.35, .80], 'hair': [.45, .42, .45], 'bun': [.45, .42, .45]}),
        ('red blouse', {'blouse': [.44, .17, .15], 'sleeve': [.44, .17, .15], 'collar': [.44, .17, .15], 'skirt': [.75, .72, .55], 'yoke': [.75, .72, .55], 'hair': [2.1, 1.9, 1.6], 'bun': [2.1, 1.9, 1.6]})]),
}

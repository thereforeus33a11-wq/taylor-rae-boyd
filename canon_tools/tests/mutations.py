"""The validator corpus: the synthetic rig, broken one rule at a time. Each case: (name, main code, mutate(rig),
files) where files=True runs the page-file checks too. SETUP[name](case_dir, outside_dir) edits files after the rig is
written. tests/corpus_expected.json holds every case's exact (code, path) set, so over-flagging is caught too."""
import json
import os
import shutil


def P(rig, pid):
    """A piece by id, or by its synthetic short name (head -> skin.head, top -> top.band)."""
    for cand in (pid, 'skin.' + pid, pid + '.band'):
        for p in rig['pieces']:
            if p['id'] == cand:
                return p
    raise KeyError(pid)


def B(rig, bid):
    return next(b for b in rig['bones'] if b['id'] == bid)


def _set(obj, key, val):
    obj[key] = val


def flip_tri(r):
    t = P(r, 'chest')['mesh']['tri']
    t[0], t[1] = t[1], t[0]


def skin_sum(r):
    P(r, 'thigh_R')['skin']['w'][0] = 0.9


def skin_joint(r):
    sk = P(r, 'forearm_R')['skin']
    sk['bones'].append('head')
    k = next(i for i in range(len(sk['w']) // 2) if sk['w'][2 * i + 1] > 0)
    sk['j'][2 * k + 1] = len(sk['bones']) - 1


def loop_bones(r):
    r['bones'].append(dict(id='head.a', parent='head.b', kind='secondary', pivot=[0, 0], rest={}, length=0))
    r['bones'].append(dict(id='head.b', parent='head.a', kind='secondary', pivot=[0, 0], rest={}, length=0))


def second_face_page(r):
    pg = dict(next(p for p in r['pages'] if p['id'] == 'face'))
    pg['id'] = 'face2'
    r['pages'].append(pg)


def outfit_always(r):
    next(p for p in r['pages'] if p['id'] == 'outfit_top0')['load'] = 'always'


def garment_unlisted(r):
    r['garments'][0]['pages'] = []


def rect_overlap(r):
    a, b = P(r, 'thigh_R'), P(r, 'thigh_L')
    b['rect'] = [a['rect'][0] + 4, a['rect'][1] + 4, b['rect'][2], b['rect'][3]]


def uv_out(r):
    P(r, 'head')['mesh']['uv'][0] = -40.0


def v_out(r):
    P(r, 'head')['mesh']['v'][1] = 9999.0


def lattice_count(r):
    m = P(r, 'belly')['mesh']
    m['type'], m['cols'], m['rows'] = 'lattice', 3, 3


def stage_final_no_face(r):
    r['stage'] = 'final'
    del r['face']


def stage_final_no_rest(r):
    r['stage'] = 'final'
    B(r, 'hand_L')['rest'] = {}
    del r['views']['front']['pArt']


def stale_base(r):
    r['bases']['synthBase']['md5'] = 'f' * 32


def side_outfit_page(r):
    pg = next(p for p in r['pages'] if p['id'] == 'outfit_top0')
    pg['load'] = {'worn': 'top', 'view': 'back'}           # the top's piece is a front piece


def skin_unknown_bone(r):
    sk = P(r, 'forearm_R')['skin']
    sk['bones'][1] = 'elbow_R'                            # not a §2.14 bone


def nan_weight(r):
    P(r, 'thigh_R')['skin']['w'][0] = float('nan')


def inf_pivot(r):
    B(r, 'head')['pivot'][0] = float('inf')


def same_switch_z(r):
    P(r, 'forearm_L')['zSwitch'] = [dict(channel='elbowFlex_L', at=90.0, hysteresis=4.0, z=305)]


def empty_view(r):
    r['views']['back'] = dict(r['views']['front'])


def garment_cycle(r):
    r['garments'].append(dict(id='belt', outfit='canon', layer=4, pages=[], wornWith=['top']))
    r['garments'][0]['wornWith'] = ['belt']


def dup_tri(r):
    t = P(r, 'head')['mesh']['tri']
    t += t[:3]


def too_many_tri(r):
    P(r, 'head')['mesh']['tri'] = [0] * 600003


def deformer_on_body(r):
    B(r, 'chest')['drive'] = 'trunkFlex / 70'


def deformer_axis(r):
    B(r, 'breathBelly')['axis'] = [0.0, 0.0]


def deformer_channel(r):
    B(r, 'breathBelly')['drive'] = 'clamp(breathe / 2, 0, 1)'


def stencil_spline(r):
    r['face']['stencils']['eye_R']['upper'] = 'lipNowhere'


def lid_spline_gone(r):
    r['face']['lidSplines']['R']['upper'] = []


def write_text(name):
    def f(d, outside):
        with open(os.path.join(d, 'pages', name), 'w') as fh:
            fh.write('this is not a png')
    return f


def write_small_png(name):
    def f(d, outside):
        from PIL import Image
        Image.new('RGBA', (16, 16), (1, 2, 3, 4)).save(os.path.join(d, 'pages', name))
    return f


def write_interlaced(name):
    def f(d, outside):
        # the same page with its IHDR saying Adam7 (and a matching CRC): both validators refuse it from the header
        import zlib
        fp = os.path.join(d, 'pages', name)
        with open(fp, 'rb') as fh:
            raw = bytearray(fh.read())
        raw[28] = 1
        raw[29:33] = zlib.crc32(bytes(raw[12:29])).to_bytes(4, 'big')
        with open(fp, 'wb') as fh:
            fh.write(bytes(raw))
    return f


def corrupt_idat(name):
    def f(d, outside):
        fp = os.path.join(d, 'pages', name)
        with open(fp, 'rb') as fh:
            raw = bytearray(fh.read())
        k = raw.index(b'IDAT') + 40                      # inside the compressed data; its CRC no longer matches
        raw[k] ^= 0xFF
        with open(fp, 'wb') as fh:
            fh.write(bytes(raw))
    return f


def symlink_out(name):
    def f(d, outside):
        fp = os.path.join(d, 'pages', name)
        os.makedirs(outside, exist_ok=True)
        tgt = os.path.join(outside, name)
        shutil.copy(fp, tgt)
        os.remove(fp)
        os.symlink(tgt, fp)
    return f


def base_symlink_out(d, outside):
    os.makedirs(os.path.join(d, 'bases'), exist_ok=True)
    os.makedirs(outside, exist_ok=True)
    tgt = os.path.join(outside, 'synth_base.png')
    with open(tgt, 'wb') as fh:
        fh.write(b'x')
    os.symlink(tgt, os.path.join(d, 'bases', 'synth_base.png'))


def pin_cycle(r):
    P(r, 'brow_L')['pin'] = {'piece': 'browStud_L', 'vertex': 0}       # browStud_L already pins brow_L


def pin_cycle_long(r):
    P(r, 'brow_L')['pin'] = {'piece': 'forehead', 'vertex': 0}
    P(r, 'forehead')['pin'] = {'piece': 'browStud_L', 'vertex': 0}    # browStud_L -> brow_L -> forehead -> browStud_L


def when_and_channel(r):
    P(r, 'forearm_R')['zSwitch'][0]['when'] = 'elbowFlex_R > 90'


def nan_in_path(r):
    r['face']['landmarks']['nasolabialFold']['L'][1][0] = float('nan')


def mixed_cycle_2(r):
    P(r, 'forehead')['pin'] = {'piece': 'foreheadLines', 'vertex': 0}     # foreheadLines already rides forehead


def mixed_cycle_3(r):
    P(r, 'brow_L')['pin'] = {'piece': 'foreheadLines', 'vertex': 0}       # brow_L -> foreheadLines (pin)
    P(r, 'forehead')['pin'] = {'piece': 'brow_L', 'vertex': 0}            # foreheadLines -> forehead (rides) -> brow_L


SETUP = {
    'png_text': write_text('body0.png'),
    'png_small': write_small_png('face.png'),
    'png_interlaced': write_interlaced('face.png'),
    'png_corrupt': corrupt_idat('outfit_top0.png'),
    'path_symlink': symlink_out('body0.png'),
    'base_symlink': base_symlink_out,
}


CASES = [
    ('shape_missing_scales', 'E_SHAPE', lambda r: r.pop('scales'), False),
    ('shape_tile', 'E_SHAPE', lambda r: _set(r, 'tile', 16), False),
    ('shape_piece_md5', 'E_SHAPE', lambda r: P(r, 'head').pop('md5'), False),
    ('shape_unknown_key', 'E_SHAPE', lambda r: _set(P(r, 'head'), 'colour', 'red'), False),
    ('shape_fade', 'E_SHAPE', lambda r: _set(r['variants'][0], 'fadeMs', 200), False),
    ('shape_hysteresis', 'E_SHAPE', lambda r: _set(P(r, 'forearm_R')['zSwitch'][0], 'hysteresis', 0), False),
    ('shape_view_name', 'E_SHAPE', lambda r: _set(r['views'], 'upside', r['views']['front']), False),
    ('shape_load', 'E_SHAPE', lambda r: _set(r['pages'][0], 'load', {'worn': 'x', 'when': 'y'}), False),
    ('dup_piece', 'E_DUP_ID', lambda r: _set(P(r, 'thigh_L'), 'id', 'skin.thigh_R'), False),
    ('dup_across', 'E_DUP_ID', lambda r: _set(r['variants'][0], 'id', 'skin.head'), False),
    ('dup_bone_piece', 'E_DUP_ID', lambda r: _set(P(r, 'head'), 'id', 'head'), False),
    ('skeleton_missing', 'E_SKELETON', lambda r: r['bones'].remove(B(r, 'toes_L')), False),
    ('skeleton_parent', 'E_SKELETON', lambda r: _set(B(r, 'hand_R'), 'parent', 'chest'), False),
    ('skeleton_extra', 'E_SKELETON', lambda r: r['bones'].append(dict(id='tail', parent='pelvis', kind='body', pivot=[0, 0], rest={}, length=0)), False),
    ('bone_parent_unknown', 'E_BONE_PARENT', lambda r: _set(B(r, 'head.hoop_R'), 'parent', 'nope'), False),
    ('bone_parent_loop', 'E_BONE_PARENT', loop_bones, False),
    ('view_piece', 'E_VIEW', lambda r: _set(P(r, 'head'), 'view', 'side_r'), False),
    ('view_base', 'E_VIEW', lambda r: _set(r['views']['front'], 'base', 'nobase'), False),
    ('page_ref', 'E_PAGE_REF', lambda r: _set(P(r, 'head'), 'page', 'nopage'), False),
    ('rect_page', 'E_RECT', lambda r: _set(P(r, 'head'), 'rect', [2040, 0] + P(r, 'head')['rect'][2:]), False),
    ('rect_frame', 'E_RECT', lambda r: _set(P(r, 'head'), 'frameRect', [300, 0] + P(r, 'head')['frameRect'][2:]), False),
    ('rect_scale', 'E_RECT', lambda r: _set(P(r, 'mouthInside'), 'texScale', 1), False),
    ('rect_overlap', 'E_RECT_OVERLAP', rect_overlap, False),
    ('mesh_odd', 'E_MESH', lambda r: P(r, 'head')['mesh']['v'].pop(), False),
    ('mesh_winding', 'E_MESH', flip_tri, False),
    ('mesh_index', 'E_MESH', lambda r: _set(P(r, 'head')['mesh']['tri'], 0, 99999), False),
    ('mesh_tri3', 'E_MESH', lambda r: P(r, 'head')['mesh']['tri'].pop(), False),
    ('mesh_vertex_out', 'E_MESH', v_out, False),
    ('mesh_lattice', 'E_MESH', lattice_count, False),
    ('uv_out', 'E_UV', uv_out, False),
    ('skin_sum', 'E_SKIN', skin_sum, False),
    ('skin_index', 'E_SKIN', lambda r: _set(P(r, 'head')['skin']['j'], 0, 7), False),
    ('skin_len', 'E_SKIN', lambda r: P(r, 'head')['skin']['w'].pop(), False),
    ('skin_own_bone', 'E_SKIN', lambda r: _set(P(r, 'head')['skin'], 'bones', ['neckLow', 'chest']), False),
    ('skin_joint', 'E_SKIN_JOINT', skin_joint, False),
    ('z_dup', 'E_Z_DUP', lambda r: _set(P(r, 'head'), 'z', 100), False),
    ('z_switch_base', 'E_Z_SWITCH', lambda r: _set(P(r, 'forearm_R')['zSwitch'][0], 'z', 260), False),
    ('z_switch_channel', 'E_Z_SWITCH', lambda r: _set(P(r, 'forearm_R')['zSwitch'][0], 'channel', '9elbow'), False),
    ('channel_unknown_switch', 'E_CHANNEL', lambda r: _set(P(r, 'forearm_R')['zSwitch'][0], 'channel', 'elbow_R.flex'), False),
    ('channel_unknown_variant', 'E_CHANNEL', lambda r: _set(r['variants'][0], 'channel', 'indexCurl_R'), False),
    ('channel_unknown_map', 'E_CHANNEL', lambda r: _set(r['maps'][0], 'drive', 'clamp(elbowBend_R / 145, 0, 1)'), False),
    ('channel_unknown_part', 'E_CHANNEL', lambda r: _set(r['views']['front'], 'pArt', {'headRoll': 5.0}), False),
    ('bone_unknown_skin', 'E_BONE_REF', skin_unknown_bone, False),
    ('bone_unknown_piece', 'E_BONE_REF', lambda r: _set(P(r, 'head'), 'bone', 'skull'), False),
    ('garment_missing', 'E_GARMENT', lambda r: P(r, 'top').pop('garment'), False),
    ('garment_state', 'E_GARMENT', lambda r: _set(P(r, 'top'), 'state', 'off'), False),
    ('garment_on_skin', 'E_GARMENT', lambda r: _set(P(r, 'head'), 'garment', 'top'), False),
    ('garment_offneeds', 'E_GARMENT', lambda r: _set(r['garments'][0], 'offNeeds', ['belt']), False),
    ('page_load_outfit', 'E_PAGE_LOAD', outfit_always, False),
    ('page_load_unlisted', 'E_PAGE_LOAD', garment_unlisted, False),
    ('page_load_skin_on_outfit', 'E_PAGE_LOAD', lambda r: _set(P(r, 'head'), 'page', 'outfit_top0'), False),
    ('page_load_view', 'E_PAGE_LOAD', side_outfit_page, False),
    ('face_page_scale', 'E_FACE_PAGE', lambda r: _set(P(r, 'mouthInside'), 'page', 'body0'), False),
    ('face_page_second', 'E_FACE_PAGE', second_face_page, False),
    ('hidden_visible', 'E_HIDDEN', lambda r: _set(P(r, 'mouthInside'), 'restVisible', True), False),
    ('hidden_map_unset', 'E_HIDDEN', lambda r: P(r, 'elbowFold_R').pop('restVisible'), False),
    ('overlap_short', 'E_OVERLAP', lambda r: _set(P(r, 'shin_L')['overlaps'][0], 'pastPx', 2.0), False),
    ('variant_piece', 'E_VARIANT', lambda r: r['variants'][0]['pieces'].append('nope'), False),
    ('variant_band', 'E_VARIANT', lambda r: _set(r['variants'][0], 'at', [40, -40]), False),
    ('variant_on_piece', 'E_VARIANT', lambda r: _set(P(r, 'head'), 'variant', 'nope'), False),
    ('map_piece', 'E_MAP', lambda r: _set(r['maps'][0], 'piece', 'nope'), False),
    ('map_depth', 'E_MAP', lambda r: _set(r['face'], 'depthMap', 'nope'), False),
    ('formula', 'E_FORMULA', lambda r: _set(r['maps'][0], 'drive', 'clamp(x, 1)'), False),
    ('base_unknown', 'E_BASE', lambda r: _set(P(r, 'head')['base'], 'name', 'other'), False),
    ('base_stale', 'E_BASE_STALE', stale_base, False),
    ('final_face', 'E_FINAL', stage_final_no_face, False),
    ('final_rest', 'E_FINAL', stage_final_no_rest, False),
    ('file_md5', 'E_FILE', lambda r: _set(r['pages'][0], 'md5', '0' * 32), True),
    ('file_rgba', 'E_FILE', lambda r: _set(r['pages'][0], 'rgbaMd5', '0' * 32), True),
    ('file_missing', 'E_FILE', lambda r: _set(r['pages'][0], 'file', 'pages/none.png'), True),
    ('tile', 'E_TILE', lambda r: _set(r['pages'][0]['tiles']['md5'], 0, '0' * 32), True),
    ('piece_md5', 'E_PIECE_MD5', lambda r: _set(P(r, 'head'), 'md5', '0' * 32), True),
    # review round (lead, 10 Dec)
    ('json_nan', 'E_SHAPE', nan_weight, False),
    ('json_inf', 'E_SHAPE', inf_pivot, False),
    ('formula_deep', 'E_FORMULA', lambda r: _set(r['maps'][0], 'drive', '(' * 200 + 'AU1_L' + ')' * 200), False),
    ('formula_long', 'E_FORMULA', lambda r: _set(r['maps'][0], 'drive', ' + '.join(['AU1_L'] * 80)), False),
    ('png_text', 'E_FILE', lambda r: None, True),
    ('png_small', 'E_FILE', lambda r: None, True),
    ('png_interlaced', 'E_FILE', lambda r: None, True),
    ('png_corrupt', 'E_FILE', lambda r: None, True),
    ('path_symlink', 'E_FILE', lambda r: None, True),
    ('base_symlink', 'E_FILE', lambda r: None, True),
    ('path_page_pattern', 'E_SHAPE', lambda r: _set(r['pages'][0], 'file', 'pages/../../x.png'), False),
    ('path_base_pattern', 'E_SHAPE', lambda r: _set(r['bases']['synthBase'], 'file', '/etc/x.png'), False),
    ('z_switch_same_target', 'E_Z_SWITCH', same_switch_z, False),
    ('z_switch_incomplete', 'E_SHAPE', lambda r: P(r, 'forearm_R')['zSwitch'][0].pop('at'), False),
    ('z_switch_when_bad', 'E_FORMULA', lambda r: _set(P(r, 'mouthInside')['zSwitch'][0], 'when', 'jawGap >'), False),
    ('z_switch_when_channel', 'E_CHANNEL', lambda r: _set(P(r, 'mouthInside')['zSwitch'][0], 'when', 'jawOpen > 5'), False),
    ('view_empty', 'E_VIEW', empty_view, False),
    ('garment_self', 'E_GARMENT', lambda r: _set(r['garments'][0], 'offNeeds', ['top']), False),
    ('garment_cycle', 'E_GARMENT', garment_cycle, False),
    ('variant_replaces_own', 'E_VARIANT', lambda r: r['variants'][0]['replaces'].append('fist_R'), False),
    ('map_not_map', 'E_MAP', lambda r: _set(r['maps'][0], 'piece', 'skin.head'), False),
    ('mesh_dup_tri', 'E_MESH', dup_tri, False),
    ('mesh_too_big', 'E_SHAPE', too_many_tri, False),
    ('pivot_far', 'E_PIVOT', lambda r: _set(B(r, 'head'), 'pivot', [5000.0, 0.0]), False),
    ('clip_unknown', 'E_FACE', lambda r: r['face']['stencils'].pop('mouth'), False),
    ('stencil_spline', 'E_FACE', stencil_spline, False),
    ('spline_gone', 'E_FACE', lid_spline_gone, False),
    ('spline_not_strip', 'E_FACE', lambda r: _set(P(r, 'forehead'), 'spline', 'lidUpper_L'), False),
    ('pin_vertex', 'E_PIN', lambda r: _set(P(r, 'browStud_L'), 'pin', {'piece': 'brow_L', 'vertex': 999}), False),
    ('pin_u_lattice', 'E_PIN', lambda r: _set(P(r, 'browStud_L'), 'pin', {'piece': 'forehead', 'u': 0.5}), False),
    ('pin_both', 'E_PIN', lambda r: _set(P(r, 'browStud_L'), 'pin', {'piece': 'brow_L', 'u': 0.5, 'vertex': 1}), False),
    ('rides_not_lattice', 'E_MAP', lambda r: _set(P(r, 'foreheadLines'), 'rides', 'brow_L'), False),
    ('rides_not_map', 'E_MAP', lambda r: _set(P(r, 'brow_L'), 'rides', 'forehead'), False),
    ('deformer_on_body', 'E_DEFORMER', deformer_on_body, False),
    ('deformer_axis', 'E_DEFORMER', deformer_axis, False),
    ('deformer_channel', 'E_CHANNEL', deformer_channel, False),
    ('view_switch_view', 'E_VIEW', lambda r: _set(r['viewSwitches'][0], 'view', 'side_r'), False),
    ('view_switch_channel', 'E_CHANNEL', lambda r: _set(r['viewSwitches'][0], 'channel', 'headTurn'), False),
    # hardening round 2 (lead, 10 Dec)
    ('pin_cycle', 'E_PIN', pin_cycle, False),
    ('pin_cycle_long', 'E_PIN', pin_cycle_long, False),
    ('rides_self', 'E_MAP', lambda r: _set(P(r, 'foreheadLines'), 'rides', 'foreheadLines'), False),
    ('when_constant', 'E_FORMULA', lambda r: _set(P(r, 'mouthInside')['zSwitch'][0], 'when', '1'), False),
    ('when_constant_view', 'E_FORMULA', lambda r: _set(r['viewSwitches'][0], 'when', '0 or 2 > 1'), False),
    ('when_and_channel', 'E_SHAPE', when_and_channel, False),
    ('when_and_at', 'E_SHAPE', lambda r: _set(P(r, 'mouthInside')['zSwitch'][0], 'at', 5.0), False),
    ('landmark_empty_list', 'E_SHAPE', lambda r: _set(r['face']['landmarks'], 'noseTip', []), False),
    ('landmark_one_in_list', 'E_SHAPE', lambda r: _set(r['face']['landmarks'], 'mouthCorners', [[150.0, 85.0]]), False),
    ('landmark_bad_key', 'E_SHAPE', lambda r: _set(r['face']['landmarks'], 'brow', {'X': [1.0, 2.0]}), False),
    ('landmark_extra_key', 'E_SHAPE', lambda r: r['face']['landmarks']['brow'].update(C=[1.0, 2.0]), False),
    ('landmark_empty_sided', 'E_SHAPE', lambda r: _set(r['face']['landmarks'], 'earLobe', {}), False),
    ('landmark_nan_path', 'E_SHAPE', nan_in_path, False),
    # hardening round 3 (lead, 10 Dec)
    ('mixed_cycle_2', 'E_PIN', mixed_cycle_2, False),
    ('mixed_cycle_3', 'E_MAP', mixed_cycle_3, False),
    ('when_true', 'E_FORMULA', lambda r: _set(P(r, 'mouthInside')['zSwitch'][0], 'when', 'true'), False),
    ('when_true_or_false', 'E_FORMULA', lambda r: _set(r['viewSwitches'][0], 'when', 'true or not false'), False),
    ('channel_named_true', 'E_Z_SWITCH', lambda r: _set(P(r, 'forearm_R')['zSwitch'][0], 'channel', 'true'), False),
    ('channel_named_and', 'E_VARIANT', lambda r: _set(r['variants'][0], 'channel', 'and'), False),
    ('part_named_false', 'E_VIEW', lambda r: _set(r['views']['front'], 'pArt', {'false': 1.0}), False),
]


def write_corpus(rig, src_dir, dst):
    """Write every case's rig to dst/<name>/rig2.json (with the pages copied for file cases). Also the clean rig.
    Returns [(name, expected, path, files)]."""
    import copy
    out = []
    os.makedirs(dst, exist_ok=True)
    for name, code, fn, files in [('clean', None, lambda r: None, True)] + CASES:
        r = copy.deepcopy(rig)
        fn(r)
        d = os.path.join(dst, name)
        os.makedirs(d, exist_ok=True)
        if files:
            shutil.copytree(os.path.join(src_dir, 'pages'), os.path.join(d, 'pages'), dirs_exist_ok=True)
        p = os.path.join(d, 'rig2.json')
        with open(p, 'w') as f:
            json.dump(r, f)                              # allow_nan: the NaN cases write what JSON.parse refuses
        if name in SETUP:
            SETUP[name](d, os.path.join(dst, '_outside', name))
        out.append((name, code, p, files))
    return out

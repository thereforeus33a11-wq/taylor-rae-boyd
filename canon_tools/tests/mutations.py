"""The validator corpus: the synthetic rig, broken one rule at a time. Each case: (name, expected code, mutate(rig),
files) where files=True runs the page-file checks too (the mutation then edits files in a copy of the rig folder)."""
import json
import os
import shutil


def P(rig, pid):
    return next(p for p in rig['pieces'] if p['id'] == pid)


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


CASES = [
    ('shape_missing_scales', 'E_SHAPE', lambda r: r.pop('scales'), False),
    ('shape_tile', 'E_SHAPE', lambda r: _set(r, 'tile', 16), False),
    ('shape_piece_md5', 'E_SHAPE', lambda r: P(r, 'head').pop('md5'), False),
    ('shape_unknown_key', 'E_SHAPE', lambda r: _set(P(r, 'head'), 'colour', 'red'), False),
    ('shape_fade', 'E_SHAPE', lambda r: _set(r['variants'][0], 'fadeMs', 200), False),
    ('shape_hysteresis', 'E_SHAPE', lambda r: _set(P(r, 'forearm_R')['zSwitch'][0], 'hysteresis', 0), False),
    ('shape_view_name', 'E_SHAPE', lambda r: _set(r['views'], 'upside', r['views']['front']), False),
    ('shape_load', 'E_SHAPE', lambda r: _set(r['pages'][0], 'load', {'worn': 'x', 'when': 'y'}), False),
    ('dup_piece', 'E_DUP_ID', lambda r: _set(P(r, 'thigh_L'), 'id', 'thigh_R'), False),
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
            json.dump(r, f)
        out.append((name, code, p, files))
    return out

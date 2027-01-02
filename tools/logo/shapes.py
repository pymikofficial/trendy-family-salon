"""The official logo of Trendy Family Salon as clean shapes, measured from the picture Munawar sent on 2 January 2027.
Everything is in the frame of that measurement (x 270 to 1515, y 85 to 1365 for the drawing)."""
import numpy as np
from scipy.interpolate import splprep, splev, PchipInterpolator
from shapely.geometry import Polygon, Point, LineString
from shapely import affinity
from shapely.ops import unary_union


def smooth(points, wobble=1.0, n=160):
    """A smooth line near the measured points. wobble is how far, on average, it may pass beside them."""
    p = np.array(points, float)
    tck, _ = splprep(p.T, s=len(p) * wobble ** 2, k=min(3, len(p) - 1))
    return np.array(splev(np.linspace(0, 1, n), tck)).T


def ribbon(points, widths, wobble=1.0, n=160):
    """A brush stroke, a smooth line that swells and thins. widths belong to the points."""
    line = smooth(points, wobble, n)
    step = np.hypot(*np.diff(line, axis=0).T)
    along = np.concatenate([[0], np.cumsum(step)])
    p = np.array(points, float)
    at = [along[np.argmin(np.hypot(*(line - q).T))] for q in p]
    at[0], at[-1] = 0, along[-1]
    at = np.maximum.accumulate(np.array(at) + np.arange(len(at)) * 1e-6)
    w = np.clip(PchipInterpolator(at, widths)(along), 0, None) / 2
    t = np.gradient(line, axis=0)
    t /= np.hypot(*t.T)[:, None]
    side = np.column_stack([-t[:, 1], t[:, 0]]) * w[:, None]
    return Polygon(np.concatenate([line + side, (line - side)[::-1]])).buffer(0)


def outline(*parts, wobble=.8):
    """A closed shape from smooth stretches that meet in corners."""
    run = []
    for part in parts:
        run.append(np.array(part, float) if len(part) < 4 else smooth(part, wobble, max(40, 14 * len(part))))
    return Polygon(np.concatenate(run)).buffer(0)


def oval(cx, cy, rx, ry, turn=0):
    return affinity.rotate(affinity.scale(Point(cx, cy).buffer(1, 90), rx, ry, origin=(cx, cy)), turn, origin=(cx, cy))


def ring(cx, cy, rx, ry, thick, turn=0):
    return oval(cx, cy, rx + thick / 2, ry + thick / 2, turn).difference(oval(cx, cy, rx - thick / 2, ry - thick / 2, turn))


def soft(shape, r):
    """Fills the sharp inner corners where two strokes meet, the way ink does."""
    return shape.buffer(r, 24).buffer(-r, 24)


flip = lambda s: affinity.scale(s, -1, 1, origin=(894, 0))

# ---------- the scissors ----------
HOLE_L, HOLE_R = oval(700.5, 287, 75.5, 96, -27), oval(1085, 287, 75, 93, 24)
UPPER = outline(                                            # left ring, handle and the blade that ends on the right
    [(546, 114), (539, 107), (538, 97), (543, 89), (553, 87), (571, 91), (591, 101), (610, 117.5), (627.5, 141), (644, 163), (662, 175),
     (682, 175), (702, 176), (735, 186), (765, 208), (786, 234), (799, 254)],
    [(804, 259)],
    [(804, 259), (807, 285), (806, 310), (801, 333), (793, 356), (789, 384), (791, 410), (801, 441), (820, 475), (841, 506), (867, 533), (893, 548)],
    [(893, 548), (907, 554), (921, 565), (933, 585), (942, 621), (953, 666), (966, 706), (980, 747), (1000, 808), (1020, 871), (1040, 935), (1060, 1000), (1078, 1063),
     (1089, 1118), (1092, 1147)],
    [(1091, 1156), (1087, 1160), (1082, 1155)],
    [(1082, 1155), (1060, 1106), (1040, 1060), (1000, 967), (960, 873), (920, 778), (899, 731)],
    [(888, 710), (876, 698)],
    [(876, 698), (868, 668), (852, 623), (834, 572), (813, 524), (795, 492), (775, 460), (755, 434), (730, 413), (700, 401), (667, 389), (641, 373), (620, 349), (607, 320), (601, 290),
     (602, 256), (611, 222), (619, 196), (617, 172), (605, 150), (585, 131), (565, 119), (546, 114)],
).difference(HOLE_L)
LOWER = outline(                                            # right ring, handle and the blade that ends on the left
    [(1003, 219), (1026, 206), (1050, 191), (1075, 180), (1101, 176), (1130, 181), (1155, 196), (1174, 220), (1184, 250), (1187, 280), (1182, 311), (1170, 340), (1150, 365),
     (1122, 385), (1098, 394), (1074, 401), (1051, 411), (1030, 428), (1012, 455), (997, 486), (984, 521), (971, 555), (957, 590), (944, 626)],
    [(905, 705), (891, 736)],
    [(891, 736), (880, 755), (860, 794), (840, 837), (820, 880), (800, 924), (780, 969), (760, 1014), (740, 1060), (720, 1106), (709, 1133), (702, 1153)],
    [(698, 1160), (694, 1158), (693, 1150)],
    [(693, 1150), (696, 1126), (704, 1090), (720, 1028), (740, 964), (760, 904), (780, 847), (800, 788), (816, 737), (832, 683), (847, 636)],
    [(880, 575)],
    [(893, 548), (912, 536), (931, 520), (951, 500), (970, 475), (985, 447), (995, 420), (999, 395), (997, 370), (990, 344), (984, 316), (982, 290), (985, 263)],
    [(981, 250), (984, 236), (992, 224), (1003, 219)],
).difference(HOLE_R)
LOWER = LOWER.difference(UPPER.buffer(.01))
SCREW = Point(895, 633).buffer(18.5, 64)
NOTCH = ribbon([(874, 696), (888, 699), (905, 701), (927, 707), (946, 718), (957, 728)], [6, 8, 7.5, 6.5, 4, 0])
BOLSTER = Polygon([(843, 648), (852, 640), (862, 668), (873, 697), (886, 711), (899, 731), (889, 739), (873, 720), (852, 706), (829, 693)]).intersection(LOWER.buffer(.5))
NECK = Polygon([(896, 549), (913, 538), (933, 524), (946, 535), (951, 556), (948, 585), (943, 622), (935, 588), (922, 565)]).intersection(LOWER.buffer(.5))

# ---------- the family ----------
WOMAN_HEAD = soft(unary_union([
    ribbon([(536, 903), (551, 894), (561, 876), (566, 848), (566, 815), (569, 787), (581, 761), (601, 738), (625, 724), (652, 717), (680, 721), (706, 733), (727, 754), (740, 780),
            (744, 808), (741, 838), (731, 867), (713, 892), (690, 909), (664, 917), (637, 912), (615, 897), (599, 873), (591, 848), (592, 829)],
           [5, 15, 17, 17, 17, 18, 18, 18, 18, 18, 18, 18, 17.5, 17.5, 17.5, 17.5, 17.5, 17.5, 17, 17, 17, 17, 17, 17, 17], .9, 320),
    ribbon([(586, 829), (600, 825), (622, 820), (648, 810), (671, 796), (686, 780), (694, 764)], [14, 16, 17, 17, 16, 14, 2], .6),
    ribbon([(694, 764), (701, 782), (715, 799), (741, 813)], [2, 12, 14, 15], .5),
    ribbon([(531, 902), (552, 906), (577, 913), (604, 917), (632, 913)], [1, 12, 15, 15, 16], .6)]), 2.2)
WOMAN = ribbon([(728, 957), (700, 948), (662, 944), (628, 947), (592, 958), (560, 981), (534, 1011), (513, 1046), (501, 1084), (497, 1122), (501, 1164), (513, 1206), (533, 1244),
                (558, 1276), (592, 1303)], [15, 16.5, 17, 17.5, 18.5, 19.5, 20, 20, 20, 20, 20, 19, 16.5, 11, 0], 1.0, 240)
WOMAN_ARM = ribbon([(582, 1048), (572, 1080), (565.5, 1110), (563, 1143), (566, 1180), (578, 1218), (598, 1252), (625, 1284), (656, 1310), (706, 1340)],
                   [0, 8, 12, 15.5, 17, 17, 15.5, 13, 9, 0], 1.0, 240)
MAN_HEAD = ring(1122, 798, 86, 91, 18)
MAN = ribbon([(1051, 934), (1080, 925), (1120, 919), (1160, 924), (1196, 939), (1230, 963), (1258, 997), (1278, 1034), (1289, 1074), (1292, 1111), (1287, 1152), (1273, 1194),
              (1253, 1233), (1226, 1269), (1186, 1304)], [16, 17, 17, 17.5, 18.5, 19.5, 20, 20, 20, 20, 20, 19, 16.5, 11.5, 0], 1.0, 240)
MAN_ARM = ribbon([(1206, 1037), (1216, 1069), (1222, 1101), (1224, 1133), (1220, 1170), (1208, 1208), (1187, 1244), (1160, 1278), (1129, 1305), (1078, 1341)],
                 [0, 8, 12, 15.5, 17, 17, 15.5, 13, 9, 0], 1.0, 240)
CHILD_HEAD = soft(unary_union([ring(890.5, 1005.5, 68, 77, 17), ribbon([(840, 947), (854, 966), (874, 983), (900, 994), (926, 1000), (957, 1004)], [10, 14, 14.5, 14.5, 16, 17], .7)]), 1.6)
def leg(side):
    """One leg of the child, a closed loop open at the top, with a flat sole."""
    x = lambda v: 891 + side * (v - 891)
    out = [(821, 1359), (806, 1359.6), (790, 1357), (776, 1348), (764, 1332), (753, 1306), (748, 1275), (748.5, 1244), (754, 1213), (765, 1184), (781, 1158), (801, 1137), (826, 1119), (857, 1106), (891, 1099)]
    back = [(891, 1112), (862, 1118), (835, 1129), (812, 1146), (794, 1167), (780, 1192), (771, 1219), (767, 1248), (767.5, 1277), (772, 1304), (781, 1327), (790, 1339), (801, 1342)]
    shin = [(801, 1342), (799, 1310), (800, 1274), (804, 1240), (813, 1212), (826, 1189)], [(826, 1189), (820, 1224), (816.5, 1262), (816.5, 1300), (818, 1330), (821, 1359)]
    at = lambda run: [(x(px), py) for px, py in run]
    return outline(at(out), at(back), at(shin[0]), at(shin[1]), wobble=.5)


CHILD = soft(unary_union([leg(1), leg(-1),
    ribbon([(768, 1061), (776, 1086), (788, 1109), (807, 1136)], [0, 7.5, 11, 17], .5),
    ribbon([(1015, 1053), (1006, 1079), (993, 1102), (974, 1128)], [0, 7.5, 11, 17], .5)]), 3)
HANDS = unary_union([ribbon([(781, 989), (790, 998), (799, 1011)], [5, 12, 2], .2), ribbon([(995, 975), (986, 990), (974, 1011)], [6, 12, 0], .2)])

# ---------- the circle around them ----------
ARC = ribbon([(567, 249), (470, 334), (386, 440), (322, 560), (288, 680), (279, 752), (285, 860), (312, 965), (360, 1073), (420, 1156), (487, 1222)],
             [1.6, 4, 6, 8, 9.5, 10, 9.5, 8, 5.6, 3.6, 1.4], 2.0, 300)
ARC_IN = ribbon([(403, 455), (356, 540), (325, 640), (312, 740), (318, 850), (341, 940), (372, 1018)], [.8, 2.6, 4, 4.6, 4, 2.6, .8], 2.0, 220)
ARCS = unary_union([ARC, flip(ARC)])
ARCS_IN = unary_union([ARC_IN, flip(ARC_IN)])
LINES = {"woman_head": WOMAN_HEAD, "woman": WOMAN, "woman_arm": WOMAN_ARM, "man_head": MAN_HEAD, "man": MAN, "man_arm": MAN_ARM, "child_head": CHILD_HEAD, "child": CHILD, "hands": HANDS}

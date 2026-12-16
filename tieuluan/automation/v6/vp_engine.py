"""
Atelier Fashion V6 — Visual Paradigm Bridge, Two-Pass Native Measurement,
Zone/Grid Layout, and Obstacle-Avoiding Orthogonal Channel Router.
"""
from __future__ import annotations

import heapq
import math
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

ROOT = Path(r"D:\PROJECTS\ISA-D\tieuluan")
WORK = ROOT / "automation" / "vp-v6-work"
V6_VPP = ROOT / "diagrams" / "AtelierFashion_V6.vpp"
V5_VPP = ROOT / "diagrams" / "AtelierFashion_V5.vpp"
OUT_DIR = ROOT / "diagrams" / "v6"


def esc(text: str) -> str:
    return (text or "").replace("\t", " ").replace("\r", "").replace("\n", "\\n")


def send_vp_job(rows: List[List[object]], timeout: int = 90) -> str:
    WORK.mkdir(parents=True, exist_ok=True)
    done = WORK / "done.txt"
    error = WORK / "error.txt"
    job = WORK / "job.tsv"
    tmp = WORK / "job.tmp"
    done.unlink(missing_ok=True)
    error.unlink(missing_ok=True)
    if job.exists():
        raise RuntimeError(f"Previous job still queued: {job}")
    payload = "\n".join("\t".join(esc(str(c)) for c in row) for row in rows)
    tmp.write_text(payload, encoding="utf-8")
    tmp.replace(job)
    deadline = time.time() + timeout
    while time.time() < deadline:
        if error.exists():
            raise RuntimeError(f"VP Plugin Error:\n{error.read_text(encoding='utf-8')}")
        if done.exists():
            return done.read_text(encoding="utf-8").strip()
        time.sleep(0.4)
    raise TimeoutError(f"Visual Paradigm did not respond within {timeout}s for {rows[0]}")


def read_measured(export_base: str) -> Dict[str, Tuple[int, int]]:
    path = WORK / f"measured_{export_base}.tsv"
    res: Dict[str, Tuple[int, int]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        k, w, h = line.split("\t")
        res[k] = (int(w), int(h))
    return res


@dataclass
class Box:
    key: str
    x: int
    y: int
    w: int
    h: int

    @property
    def left(self) -> int:
        return self.x

    @property
    def right(self) -> int:
        return self.x + self.w

    @property
    def top(self) -> int:
        return self.y

    @property
    def bottom(self) -> int:
        return self.y + self.h

    @property
    def cx(self) -> int:
        return self.x + self.w // 2

    @property
    def cy(self) -> int:
        return self.y + self.h // 2

    def contains_point(self, px: int, py: int, pad: int = 0) -> bool:
        return (self.x - pad) < px < (self.right + pad) and (self.y - pad) < py < (self.bottom + pad)

    def intersects_segment(self, x1: int, y1: int, x2: int, y2: int, pad: int = 8) -> bool:
        # Axis-aligned segment vs inflated box
        lx, rx = self.x - pad, self.right + pad
        ty, by = self.y - pad, self.bottom + pad
        if x1 == x2:  # vertical
            if lx < x1 < rx:
                sy1, sy2 = (y1, y2) if y1 <= y2 else (y2, y1)
                return sy2 > ty and sy1 < by
            return False
        if y1 == y2:  # horizontal
            if ty < y1 < by:
                sx1, sx2 = (x1, x2) if x1 <= x2 else (x2, x1)
                return sx2 > lx and sx1 < rx
            return False
        return True  # non-orthogonal disallowed


def simplify_orthogonal(pts: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    if not pts:
        return []
    dedup = [pts[0]]
    for p in pts[1:]:
        if p != dedup[-1]:
            dedup.append(p)
    if len(dedup) <= 2:
        return dedup
    out = [dedup[0]]
    for i in range(1, len(dedup) - 1):
        ax, ay = out[-1]
        bx, by = dedup[i]
        cx, cy = dedup[i + 1]
        if (ax == bx == cx) or (ay == by == cy):
            continue
        out.append((bx, by))
    out.append(dedup[-1])
    return out


def format_points(pts: Sequence[Tuple[int, int]]) -> str:
    return ";".join(f"{int(x)},{int(y)}" for x, y in pts)


def check_box_overlaps(boxes: Dict[str, Box], margin: int = 4) -> List[Tuple[str, str]]:
    keys = list(boxes.keys())
    overlaps = []
    for i in range(len(keys)):
        a = boxes[keys[i]]
        for j in range(i + 1, len(keys)):
            b = boxes[keys[j]]
            if (a.left - margin < b.right and a.right + margin > b.left and
                    a.top - margin < b.bottom and a.bottom + margin > b.top):
                overlaps.append((a.key, b.key))
    return overlaps


class OrthogonalRouter:
    """
    Channel-based orthogonal A* router with port spreading, obstacle avoidance,
    parallel track staggering, and minimal crossings.
    """

    def __init__(
        self,
        boxes: Dict[str, Box],
        x_channels: Sequence[int],
        y_channels: Sequence[int],
        box_pad: int = 12,
        stub_len: int = 24,
    ):
        self.boxes = boxes
        self.box_pad = box_pad
        self.stub_len = stub_len
        # Expand channels with staggered parallel tracks (-24, -12, 0, +12, +24)
        xs = set()
        for c in x_channels:
            for off in (-28, -14, 0, 14, 28):
                xs.add(int(c + off))
        ys = set()
        for c in y_channels:
            for off in (-28, -14, 0, 14, 28):
                ys.add(int(c + off))
        self.base_xs = sorted(xs)
        self.base_ys = sorted(ys)
        self.used_h_segs: List[Tuple[int, int, int]] = []  # (y, x1, x2)
        self.used_v_segs: List[Tuple[int, int, int]] = []  # (x, y1, y2)

    def record_path(self, pts: Sequence[Tuple[int, int]]) -> None:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if y1 == y2 and x1 != x2:
                self.used_h_segs.append((y1, min(x1, x2), max(x1, x2)))
            elif x1 == x2 and y1 != y2:
                self.used_v_segs.append((x1, min(y1, y2), max(y1, y2)))

    def _segment_blocked(self, x1: int, y1: int, x2: int, y2: int, ignore: set) -> bool:
        for k, b in self.boxes.items():
            if k in ignore:
                continue
            if b.intersects_segment(x1, y1, x2, y2, pad=self.box_pad):
                return True
        return False

    def _segment_penalty(self, x1: int, y1: int, x2: int, y2: int) -> int:
        pen = 0
        if y1 == y2:
            xa, xb = (x1, x2) if x1 <= x2 else (x2, x1)
            for hy, h1, h2 in self.used_h_segs:
                if hy == y1 and not (xb <= h1 or xa >= h2):
                    pen += 6000  # strongly avoid colinear overlap
                elif abs(hy - y1) < 10 and not (xb <= h1 or xa >= h2):
                    pen += 400
            for vx, v1, v2 in self.used_v_segs:
                if xa < vx < xb and v1 < y1 < v2:
                    pen += 280  # perpendicular crossing
        elif x1 == x2:
            ya, yb = (y1, y2) if y1 <= y2 else (y2, y1)
            for vx, v1, v2 in self.used_v_segs:
                if vx == x1 and not (yb <= v1 or ya >= v2):
                    pen += 6000
                elif abs(vx - x1) < 10 and not (yb <= v1 or ya >= v2):
                    pen += 400
            for hy, h1, h2 in self.used_h_segs:
                if ya < hy < yb and h1 < x1 < h2:
                    pen += 280
        return pen

    def _pin_and_stub(self, box: Box, side: str, ratio: float) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        r = max(0.14, min(0.86, ratio))
        if side == "N":
            px = int(box.x + box.w * r)
            return (px, box.top), (px, box.top - self.stub_len)
        if side == "S":
            px = int(box.x + box.w * r)
            return (px, box.bottom), (px, box.bottom + self.stub_len)
        if side == "W":
            py = int(box.y + box.h * r)
            return (box.left, py), (box.left - self.stub_len, py)
        if side == "E":
            py = int(box.y + box.h * r)
            return (box.right, py), (box.right + self.stub_len, py)
        raise ValueError(f"Unknown side {side}")

    def route_self_loop(self, key: str, offset: int = 58) -> List[Tuple[int, int]]:
        b = self.boxes[key]
        p1 = (b.right, b.y + int(b.h * 0.35))
        p2 = (b.right + offset, p1[1])
        p3 = (b.right + offset, b.top - offset)
        p4 = (b.x + int(b.w * 0.65), b.top - offset)
        p5 = (p4[0], b.top)
        pts = simplify_orthogonal([p1, p2, p3, p4, p5])
        self.record_path(pts)
        return pts

    def route_tree_bus(
        self,
        parent_key: str,
        child_keys: List[str],
        parent_side: str = "S",
        bus_offset: int = 36,
    ) -> Dict[str, List[Tuple[int, int]]]:
        """Clean UML Generalization / Realization tree fork with shared bus."""
        p = self.boxes[parent_key]
        res: Dict[str, List[Tuple[int, int]]] = {}
        if parent_side == "S":
            px = p.cx
            p_pin = (px, p.bottom)
            min_child_top = min(self.boxes[c].top for c in child_keys)
            y_bus = (p.bottom + min_child_top) // 2 if min_child_top > p.bottom + 20 else p.bottom + bus_offset
            for ck in child_keys:
                cb = self.boxes[ck]
                c_pin = (cb.cx, cb.top)
                pts = simplify_orthogonal([p_pin, (px, y_bus), (cb.cx, y_bus), c_pin])
                res[ck] = pts
                self.record_path(pts)
        elif parent_side == "N":
            px = p.cx
            p_pin = (px, p.top)
            max_child_bot = max(self.boxes[c].bottom for c in child_keys)
            y_bus = (p.top + max_child_bot) // 2 if p.top > max_child_bot + 20 else p.top - bus_offset
            for ck in child_keys:
                cb = self.boxes[ck]
                c_pin = (cb.cx, cb.bottom)
                pts = simplify_orthogonal([p_pin, (px, y_bus), (cb.cx, y_bus), c_pin])
                res[ck] = pts
                self.record_path(pts)
        elif parent_side == "E":
            py = p.cy
            p_pin = (p.right, py)
            min_child_left = min(self.boxes[c].left for c in child_keys)
            x_bus = (p.right + min_child_left) // 2 if min_child_left > p.right + 20 else p.right + bus_offset
            for ck in child_keys:
                cb = self.boxes[ck]
                c_pin = (cb.left, cb.cy)
                pts = simplify_orthogonal([p_pin, (x_bus, py), (x_bus, cb.cy), c_pin])
                res[ck] = pts
                self.record_path(pts)
        elif parent_side == "W":
            py = p.cy
            p_pin = (p.left, py)
            max_child_right = max(self.boxes[c].right for c in child_keys)
            x_bus = (p.left + max_child_right) // 2 if p.left > max_child_right + 20 else p.left - bus_offset
            for ck in child_keys:
                cb = self.boxes[ck]
                c_pin = (cb.right, cb.cy)
                pts = simplify_orthogonal([p_pin, (x_bus, py), (x_bus, cb.cy), c_pin])
                res[ck] = pts
                self.record_path(pts)
        return res

    def route_edge(
        self,
        from_key: str,
        to_key: str,
        from_side: str,
        to_side: str,
        from_ratio: float = 0.5,
        to_ratio: float = 0.5,
    ) -> List[Tuple[int, int]]:
        if from_key == to_key:
            return self.route_self_loop(from_key)
        fb = self.boxes[from_key]
        tb = self.boxes[to_key]
        p_start, s_start = self._pin_and_stub(fb, from_side, from_ratio)
        p_end, s_end = self._pin_and_stub(tb, to_side, to_ratio)
        ignore = {from_key, to_key}

        # Fast-path: direct unobstructed straight line between pins
        if from_side in ("E", "W") and to_side in ("E", "W") and abs(p_start[1] - p_end[1]) <= 10:
            ymid = (p_start[1] + p_end[1]) // 2
            if (fb.top + 10 < ymid < fb.bottom - 10) and (tb.top + 10 < ymid < tb.bottom - 10):
                ps = (p_start[0], ymid)
                pe = (p_end[0], ymid)
                if not self._segment_blocked(ps[0], ps[1], pe[0], pe[1], ignore) and self._segment_penalty(ps[0], ps[1], pe[0], pe[1]) < 4000:
                    pts = [ps, pe]
                    self.record_path(pts)
                    return pts
        if from_side in ("N", "S") and to_side in ("N", "S") and abs(p_start[0] - p_end[0]) <= 10:
            xmid = (p_start[0] + p_end[0]) // 2
            if (fb.left + 10 < xmid < fb.right - 10) and (tb.left + 10 < xmid < tb.right - 10):
                ps = (xmid, p_start[1])
                pe = (xmid, p_end[1])
                if not self._segment_blocked(ps[0], ps[1], pe[0], pe[1], ignore) and self._segment_penalty(ps[0], ps[1], pe[0], pe[1]) < 4000:
                    pts = [ps, pe]
                    self.record_path(pts)
                    return pts

        # Build local Hanan + channel coordinate grid
        xs = sorted(set(self.base_xs + [s_start[0], s_end[0]]))
        ys = sorted(set(self.base_ys + [s_start[1], s_end[1]]))
        xi_map = {x: i for i, x in enumerate(xs)}
        yi_map = {y: i for i, y in enumerate(ys)}
        start_idx = (xi_map[s_start[0]], yi_map[s_start[1]])
        end_idx = (xi_map[s_end[0]], yi_map[s_end[1]])

        # A* state: (ix, iy, last_dir) where last_dir in (0=none, 1=H, 2=V)
        init_dir = 1 if from_side in ("E", "W") else 2
        pq: List[Tuple[int, int, int, int, int]] = []
        heapq.heappush(pq, (0, 0, start_idx[0], start_idx[1], init_dir))
        best: Dict[Tuple[int, int, int], int] = {(start_idx[0], start_idx[1], init_dir): 0}
        parent: Dict[Tuple[int, int, int], Optional[Tuple[int, int, int]]] = {(start_idx[0], start_idx[1], init_dir): None}
        end_state: Optional[Tuple[int, int, int]] = None

        nx, ny = len(xs), len(ys)
        ex, ey = s_end

        # During A* between s_start and s_end (which are outside both boxes by stub_len > box_pad),
        # ALL boxes including from_key and to_key are HARD OBSTACLES so paths never cut back through them!
        all_boxes_blocked: set = set()

        while pq:
            f, g, ix, iy, d_prev = heapq.heappop(pq)
            if g > best.get((ix, iy, d_prev), 10**18):
                continue
            if (ix, iy) == end_idx:
                end_state = (ix, iy, d_prev)
                break
            cx, cy = xs[ix], ys[iy]
            for dx, dy, ndir in ((1, 0, 1), (-1, 0, 1), (0, 1, 2), (0, -1, 2)):
                nix, niy = ix + dx, iy + dy
                if not (0 <= nix < nx and 0 <= niy < ny):
                    continue
                nxp, nyp = xs[nix], ys[niy]
                if self._segment_blocked(cx, cy, nxp, nyp, all_boxes_blocked):
                    continue
                step_cost = abs(nxp - cx) + abs(nyp - cy)
                if ndir != d_prev:
                    step_cost += 90
                step_cost += self._segment_penalty(cx, cy, nxp, nyp)
                ng = g + step_cost
                st = (nix, niy, ndir)
                if ng < best.get(st, 10**18):
                    best[st] = ng
                    parent[st] = (ix, iy, d_prev)
                    h = abs(ex - nxp) + abs(ey - nyp)
                    heapq.heappush(pq, (ng + h, ng, nix, niy, ndir))

        if end_state is None:
            # Fallback clean L/Z path along outer margin
            pts = simplify_orthogonal([p_start, s_start, (s_start[0], s_end[1]), s_end, p_end])
            self.record_path(pts)
            return pts

        path: List[Tuple[int, int]] = []
        cur: Optional[Tuple[int, int, int]] = end_state
        while cur is not None:
            path.append((xs[cur[0]], ys[cur[1]]))
            cur = parent[cur]
        path.reverse()
        pts = simplify_orthogonal([p_start] + path + [p_end])
        self.record_path(pts)
        return pts


def pick_best_sides(fb: Box, tb: Box) -> Tuple[str, str]:
    dx = tb.cx - fb.cx
    dy = tb.cy - fb.cy
    if abs(dx) >= abs(dy):
        return ("E", "W") if dx >= 0 else ("W", "E")
    return ("S", "N") if dy >= 0 else ("N", "S")


def assign_spread_ratios(
    edges: List[dict],
    boxes: Dict[str, Box],
) -> None:
    """
    Assigns clean non-overlapping from_ratio / to_ratio on every edge's
    attachment side, sorted by the opposite endpoint coordinate so lines never twist.
    """
    side_buckets: Dict[Tuple[str, str], List[Tuple[float, dict, str]]] = {}
    for e in edges:
        if e.get("from") == e.get("to") or e.get("skip_auto_route"):
            continue
        fk, tk = e["from"], e["to"]
        fb, tb = boxes[fk], boxes[tk]
        fs = e.get("from_side")
        ts = e.get("to_side")
        if not fs or not ts:
            afs, ats = pick_best_sides(fb, tb)
            fs = fs or afs
            ts = ts or ats
            e["from_side"] = fs
            e["to_side"] = ts
        sort_f = tb.cx if fs in ("N", "S") else tb.cy
        sort_t = fb.cx if ts in ("N", "S") else fb.cy
        side_buckets.setdefault((fk, fs), []).append((sort_f, e, "from_ratio"))
        side_buckets.setdefault((tk, ts), []).append((sort_t, e, "to_ratio"))

    for (k, side), items in side_buckets.items():
        items.sort(key=lambda t: t[0])
        n = len(items)
        for idx, (_, e, attr) in enumerate(items):
            if attr in e and e[attr] is not None:
                continue
            if n == 1:
                e[attr] = 0.5
            else:
                e[attr] = 0.18 + 0.64 * (idx / (n - 1))


def audit_routes(
    boxes: Dict[str, Box],
    routed: Dict[str, Tuple[str, str, List[Tuple[int, int]]]],
) -> dict:
    overlaps = check_box_overlaps(boxes)
    collisions = []
    h_segs = []
    v_segs = []
    for ek, (fk, tk, pts) in routed.items():
        nseg = len(pts) - 1
        for idx, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:])):
            for bk, b in boxes.items():
                if bk == fk and idx == 0:
                    continue
                if bk == tk and idx == nseg - 1:
                    continue
                if b.intersects_segment(x1, y1, x2, y2, pad=2):
                    collisions.append((ek, bk))
            if y1 == y2 and x1 != x2:
                h_segs.append((ek, y1, min(x1, x2), max(x1, x2)))
            elif x1 == x2 and y1 != y2:
                v_segs.append((ek, x1, min(y1, y2), max(y1, y2)))
    crossings = 0
    for ek1, hy, h1, h2 in h_segs:
        for ek2, vx, v1, v2 in v_segs:
            if ek1 != ek2 and h1 < vx < h2 and v1 < hy < v2:
                crossings += 1
    return {
        "box_overlaps": overlaps,
        "edge_box_collisions": collisions,
        "orthogonal_crossings": crossings,
    }

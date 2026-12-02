/* Шахматный движок «Первый ход»: правила, нотация, компьютерный соперник. */
(function (root) {
  'use strict';
  const FILES = 'abcdefgh';
  const KN = [[1,2],[2,1],[-1,2],[-2,1],[1,-2],[2,-1],[-1,-2],[-2,-1]];
  const KG = [[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]];
  const RD = [[1,0],[-1,0],[0,1],[0,-1]];
  const BD = [[1,1],[1,-1],[-1,1],[-1,-1]];
  const QD = RD.concat(BD);
  const START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';

  const isW = p => p >= 'A' && p <= 'Z';
  const colorOf = p => (p ? (isW(p) ? 'w' : 'b') : null);
  const sqName = i => FILES[i & 7] + (8 - (i >> 3));
  const sqIdx = n => (8 - +n[1]) * 8 + FILES.indexOf(n[0]);
  const onB = (f, r) => f >= 0 && f < 8 && r >= 0 && r < 8;

  function parseFEN(fen) {
    const [pos, turn, cas, ep, half, full] = fen.trim().split(/\s+/);
    const b = new Array(64).fill(null);
    let i = 0;
    for (const ch of pos) {
      if (ch === '/') continue;
      if (/\d/.test(ch)) i += +ch; else b[i++] = ch;
    }
    return { b, turn: turn || 'w', castle: cas && cas !== '-' ? cas : '',
      ep: ep && ep !== '-' ? sqIdx(ep) : -1, half: +half || 0, full: +full || 1 };
  }

  function toFEN(s) {
    let out = '';
    for (let r = 0; r < 8; r++) {
      let e = 0;
      for (let f = 0; f < 8; f++) {
        const p = s.b[r * 8 + f];
        if (!p) { e++; continue; }
        if (e) { out += e; e = 0; }
        out += p;
      }
      if (e) out += e;
      if (r < 7) out += '/';
    }
    return `${out} ${s.turn} ${s.castle || '-'} ${s.ep >= 0 ? sqName(s.ep) : '-'} ${s.half} ${s.full}`;
  }
  const posKey = s => toFEN(s).split(' ').slice(0, 4).join(' ');

  function attacked(b, sq, by) {
    const f = sq & 7, r = sq >> 3, w = by === 'w';
    const pr = w ? r + 1 : r - 1;
    const P = w ? 'P' : 'p', N = w ? 'N' : 'n', K = w ? 'K' : 'k';
    const R = w ? 'R' : 'r', B = w ? 'B' : 'b', Q = w ? 'Q' : 'q';
    if (pr >= 0 && pr < 8) {
      if (f > 0 && b[pr * 8 + f - 1] === P) return true;
      if (f < 7 && b[pr * 8 + f + 1] === P) return true;
    }
    for (const [df, dr] of KN) { const ff = f + df, rr = r + dr; if (onB(ff, rr) && b[rr * 8 + ff] === N) return true; }
    for (const [df, dr] of KG) { const ff = f + df, rr = r + dr; if (onB(ff, rr) && b[rr * 8 + ff] === K) return true; }
    for (const [df, dr] of RD) {
      let ff = f + df, rr = r + dr;
      while (onB(ff, rr)) { const p = b[rr * 8 + ff]; if (p) { if (p === R || p === Q) return true; break; } ff += df; rr += dr; }
    }
    for (const [df, dr] of BD) {
      let ff = f + df, rr = r + dr;
      while (onB(ff, rr)) { const p = b[rr * 8 + ff]; if (p) { if (p === B || p === Q) return true; break; } ff += df; rr += dr; }
    }
    return false;
  }

  function pseudo(s) {
    const { b, turn } = s, w = turn === 'w', mv = [];
    const opp = w ? 'b' : 'w';
    for (let sq = 0; sq < 64; sq++) {
      const p = b[sq];
      if (!p || isW(p) !== w) continue;
      const t = p.toLowerCase(), f = sq & 7, r = sq >> 3;
      if (t === 'p') {
        const dir = w ? -1 : 1, start = w ? 6 : 1, last = w ? 0 : 7, r1 = r + dir;
        const push = (to, cap, extra) => {
          if ((to >> 3) === last) for (const pr of 'qrbn') mv.push({ from: sq, to, piece: p, captured: cap, promo: w ? pr.toUpperCase() : pr });
          else mv.push(Object.assign({ from: sq, to, piece: p, captured: cap }, extra));
        };
        if (r1 < 0 || r1 > 7) continue;
        const t1 = r1 * 8 + f;
        if (!b[t1]) {
          push(t1, null);
          if (r === start) { const t2 = (r + 2 * dir) * 8 + f; if (!b[t2]) mv.push({ from: sq, to: t2, piece: p, captured: null, double: true }); }
        }
        for (const df of [-1, 1]) {
          const ff = f + df; if (ff < 0 || ff > 7) continue;
          const to = r1 * 8 + ff, q = b[to];
          if (q && isW(q) !== w) push(to, q);
          else if (to === s.ep && !q) mv.push({ from: sq, to, piece: p, captured: w ? 'p' : 'P', ep: true });
        }
      } else if (t === 'n' || t === 'k') {
        for (const [df, dr] of (t === 'n' ? KN : KG)) {
          const ff = f + df, rr = r + dr; if (!onB(ff, rr)) continue;
          const to = rr * 8 + ff, q = b[to];
          if (!q || isW(q) !== w) mv.push({ from: sq, to, piece: p, captured: q });
        }
        if (t === 'k' && sq === (w ? 60 : 4)) {
          const R = w ? 'R' : 'r';
          if (s.castle.includes(w ? 'K' : 'k') && b[sq + 3] === R && !b[sq + 1] && !b[sq + 2] &&
              !attacked(b, sq, opp) && !attacked(b, sq + 1, opp) && !attacked(b, sq + 2, opp))
            mv.push({ from: sq, to: sq + 2, piece: p, captured: null, castle: 'K' });
          if (s.castle.includes(w ? 'Q' : 'q') && b[sq - 4] === R && !b[sq - 1] && !b[sq - 2] && !b[sq - 3] &&
              !attacked(b, sq, opp) && !attacked(b, sq - 1, opp) && !attacked(b, sq - 2, opp))
            mv.push({ from: sq, to: sq - 2, piece: p, captured: null, castle: 'Q' });
        }
      } else {
        for (const [df, dr] of (t === 'r' ? RD : t === 'b' ? BD : QD)) {
          let ff = f + df, rr = r + dr;
          while (onB(ff, rr)) {
            const to = rr * 8 + ff, q = b[to];
            if (q) { if (isW(q) !== w) mv.push({ from: sq, to, piece: p, captured: q }); break; }
            mv.push({ from: sq, to, piece: p, captured: null });
            ff += df; rr += dr;
          }
        }
      }
    }
    return mv;
  }

  function make(s, m) {
    const b = s.b.slice(), w = s.turn === 'w';
    b[m.to] = m.promo || m.piece; b[m.from] = null;
    if (m.ep) b[m.to + (w ? 8 : -8)] = null;
    if (m.castle === 'K') { b[m.from + 1] = b[m.from + 3]; b[m.from + 3] = null; }
    if (m.castle === 'Q') { b[m.from - 1] = b[m.from - 4]; b[m.from - 4] = null; }
    let c = s.castle;
    if (c) {
      if (m.piece === 'K') c = c.replace('K', '').replace('Q', '');
      if (m.piece === 'k') c = c.replace('k', '').replace('q', '');
      for (const x of [m.from, m.to]) {
        if (x === 63) c = c.replace('K', ''); if (x === 56) c = c.replace('Q', '');
        if (x === 7) c = c.replace('k', ''); if (x === 0) c = c.replace('q', '');
      }
    }
    return { b, turn: w ? 'b' : 'w', castle: c, ep: m.double ? (m.from + m.to) / 2 : -1,
      half: (m.piece === 'P' || m.piece === 'p' || m.captured) ? 0 : s.half + 1, full: s.full + (w ? 0 : 1) };
  }

  const kingSq = (b, c) => b.indexOf(c === 'w' ? 'K' : 'k');
  function inCheck(s, c) {
    c = c || s.turn;
    const k = kingSq(s.b, c);
    return k >= 0 && attacked(s.b, k, c === 'w' ? 'b' : 'w');
  }
  const legal = s => pseudo(s).filter(m => !inCheck(make(s, m), s.turn));

  function insufficient(s) {
    const rest = s.b.filter(p => p && p !== 'K' && p !== 'k');
    if (!rest.length) return true;
    return rest.length === 1 && /[nbNB]/.test(rest[0]);
  }

  /* status: 'play' | 'mate' | 'stalemate' | 'fifty' | 'material' | 'repetition' */
  function status(s, keys) {
    if (!legal(s).length) return inCheck(s) ? 'mate' : 'stalemate';
    if (s.half >= 100) return 'fifty';
    if (insufficient(s)) return 'material';
    if (keys) { const k = posKey(s); if (keys.filter(x => x === k).length >= 3) return 'repetition'; }
    return 'play';
  }

  const RU = { K: 'Кр', Q: 'Ф', R: 'Л', B: 'С', N: 'К' };
  function san(s, m, moves) {
    moves = moves || legal(s);
    let out;
    if (m.castle) out = m.castle === 'K' ? '0-0' : '0-0-0';
    else {
      const t = m.piece.toUpperCase();
      if (t === 'P') {
        out = m.captured ? FILES[m.from & 7] + ':' + sqName(m.to) : sqName(m.to);
        if (m.promo) out += RU[m.promo.toUpperCase()];
      } else {
        out = RU[t];
        const amb = moves.filter(o => o.piece === m.piece && o.to === m.to && o.from !== m.from);
        if (amb.length) {
          const sameFile = amb.some(o => (o.from & 7) === (m.from & 7));
          const sameRank = amb.some(o => (o.from >> 3) === (m.from >> 3));
          out += !sameFile ? FILES[m.from & 7] : !sameRank ? sqName(m.from)[1] : sqName(m.from);
        }
        out += (m.captured ? ':' : '') + sqName(m.to);
      }
    }
    const ns = make(s, m);
    if (inCheck(ns)) out += legal(ns).length ? '+' : '#';
    return out;
  }

  function hasMateIn1(s) {
    return legal(s).find(m => { const n = make(s, m); return inCheck(n) && !legal(n).length; }) || null;
  }

  /* ---------- Компьютерный соперник ---------- */
  const VAL = { p: 100, n: 320, b: 330, r: 500, q: 900, k: 0 };
  const PST = {
    p: [0,0,0,0,0,0,0,0, 50,50,50,50,50,50,50,50, 10,10,20,30,30,20,10,10, 5,5,10,25,25,10,5,5,
        0,0,0,20,20,0,0,0, 5,-5,-10,0,0,-10,-5,5, 5,10,10,-20,-20,10,10,5, 0,0,0,0,0,0,0,0],
    n: [-50,-40,-30,-30,-30,-30,-40,-50, -40,-20,0,0,0,0,-20,-40, -30,0,10,15,15,10,0,-30, -30,5,15,20,20,15,5,-30,
        -30,0,15,20,20,15,0,-30, -30,5,10,15,15,10,5,-30, -40,-20,0,5,5,0,-20,-40, -50,-40,-30,-30,-30,-30,-40,-50],
    b: [-20,-10,-10,-10,-10,-10,-10,-20, -10,0,0,0,0,0,0,-10, -10,0,5,10,10,5,0,-10, -10,5,5,10,10,5,5,-10,
        -10,0,10,10,10,10,0,-10, -10,10,10,10,10,10,10,-10, -10,5,0,0,0,0,5,-10, -20,-10,-10,-10,-10,-10,-10,-20],
    r: [0,0,0,0,0,0,0,0, 5,10,10,10,10,10,10,5, -5,0,0,0,0,0,0,-5, -5,0,0,0,0,0,0,-5,
        -5,0,0,0,0,0,0,-5, -5,0,0,0,0,0,0,-5, -5,0,0,0,0,0,0,-5, 0,0,0,5,5,0,0,0],
    q: [-20,-10,-10,-5,-5,-10,-10,-20, -10,0,0,0,0,0,0,-10, -10,0,5,5,5,5,0,-10, -5,0,5,5,5,5,0,-5,
        0,0,5,5,5,5,0,-5, -10,5,5,5,5,5,0,-10, -10,0,5,0,0,0,0,-10, -20,-10,-10,-5,-5,-10,-10,-20],
    k: [-30,-40,-40,-50,-50,-40,-40,-30, -30,-40,-40,-50,-50,-40,-40,-30, -30,-40,-40,-50,-50,-40,-40,-30, -30,-40,-40,-50,-50,-40,-40,-30,
        -20,-30,-30,-40,-40,-30,-30,-20, -10,-20,-20,-20,-20,-20,-20,-10, 20,20,0,0,0,0,20,20, 20,30,10,0,0,10,30,20],
    ke: [-50,-40,-30,-20,-20,-30,-40,-50, -30,-20,-10,0,0,-10,-20,-30, -30,-10,20,30,30,20,-10,-30, -30,-10,30,40,40,30,-10,-30,
        -30,-10,30,40,40,30,-10,-30, -30,-10,20,30,30,20,-10,-30, -30,-30,0,0,0,0,-30,-30, -50,-30,-30,-30,-30,-30,-30,-50]
  };
  function evaluate(s) {
    let score = 0, heavy = 0;
    for (const p of s.b) if (p && 'qQrRbBnN'.includes(p)) heavy += VAL[p.toLowerCase()];
    const endgame = heavy <= 2600;
    for (let i = 0; i < 64; i++) {
      const p = s.b[i]; if (!p) continue;
      const t = p.toLowerCase(), w = isW(p);
      const idx = w ? i : (7 - (i >> 3)) * 8 + (i & 7);
      const v = VAL[t] + (t === 'k' && endgame ? PST.ke : PST[t])[idx];
      score += w ? v : -v;
    }
    return s.turn === 'w' ? score : -score;
  }
  const MATE = 100000;
  const order = ms => ms.sort((a, b) => score(b) - score(a));
  function score(m) {
    let v = 0;
    if (m.captured) v += 10 * VAL[m.captured.toLowerCase()] - VAL[m.piece.toLowerCase()] + 1000;
    if (m.promo) v += 800;
    return v;
  }
  function quiesce(s, alpha, beta, qd, ctx) {
    ctx.nodes++;
    const stand = evaluate(s);
    if (stand >= beta) return beta;
    if (stand > alpha) alpha = stand;
    if (qd > 5) return alpha;
    for (const m of order(pseudo(s).filter(m => m.captured || m.promo === 'Q' || m.promo === 'q'))) {
      const ns = make(s, m);
      if (inCheck(ns, s.turn)) continue;
      const v = -quiesce(ns, -beta, -alpha, qd + 1, ctx);
      if (v >= beta) return beta;
      if (v > alpha) alpha = v;
    }
    return alpha;
  }
  function negamax(s, depth, alpha, beta, ply, ctx) {
    if (depth <= 0) return quiesce(s, alpha, beta, 0, ctx);
    ctx.nodes++;
    let any = false;
    for (const m of order(pseudo(s))) {
      const ns = make(s, m);
      if (inCheck(ns, s.turn)) continue;
      any = true;
      const v = -negamax(ns, depth - 1, -beta, -alpha, ply + 1, ctx);
      if (v >= beta) return beta;
      if (v > alpha) alpha = v;
    }
    if (!any) return inCheck(s) ? -MATE + ply : 0;
    return alpha;
  }
  /* level: 1 — новичок, 2 — любитель, 3 — разрядник */
  function bestMove(s, level, rnd) {
    rnd = rnd || Math.random;
    const moves = order(legal(s));
    if (!moves.length) return null;
    const depth = level >= 3 ? 3 : level === 2 ? 2 : 1;
    const noise = level >= 3 ? 4 : level === 2 ? 25 : 120;
    const ctx = { nodes: 0 };
    let best = null, bestV = -Infinity;
    for (const m of moves) {
      const v = -negamax(make(s, m), depth - 1, -MATE - 1, MATE + 1, 1, ctx) + rnd() * noise;
      if (v > bestV) { bestV = v; best = m; }
    }
    return best;
  }

  root.Chess = { START, parseFEN, toFEN, posKey, pseudo, legal, make, inCheck, attacked, status, san,
    hasMateIn1, bestMove, evaluate, sqName, sqIdx, colorOf, isW };
})(typeof window !== 'undefined' ? window : globalThis);

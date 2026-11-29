#!/usr/bin/env python3
"""Normalize raw BeatAPI X/Twitter user timeline responses into a clean per-post JSON list.

Supports:
  - Full BeatAPI capability envelope (`{"data": {"user": ..., "timeline": [...]}}`)
  - Nested `data.data` wrappers
  - BeatAPI MCP `preview` shape (`{"items": [...]}` or `{"data": {"items": [...]}}`)

Usage: python3 normalize_x_posts.py raw/x_posts_p1.json [raw/x_posts_p2.json ...] --out raw/x_posts_normalized.json
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timedelta, timezone

COST = re.compile(r'\$\s?\d|\bcost|cheap|\d+x (the )?(cost|price)|price', re.I)
TIME = re.compile(r'\b\d+\s?(m|min|s|sec|h|hr)s?\b|\d+m \d+s|faster|slower|minutes|hours', re.I)


def parse_created_at(val):
    s = str(val or '').strip()
    if not s:
        return ''
    try:
        return datetime.strptime(s, '%a %b %d %H:%M:%S %z %Y').isoformat()
    except ValueError:
        try:
            return datetime.fromisoformat(s.replace('Z', '+00:00')).isoformat()
        except ValueError:
            return s


def kind(p, self_handle=None):
    t = p.get('text') or ''
    if t.startswith('RT @') or p.get('retweeted'):
        return 'repost'
    tid = str(p.get('tweet_id') or p.get('id') or '')
    cid = p.get('conversation_id')
    cid_str = str(cid) if cid is not None else None
    reply_to_user = str(p.get('in_reply_to_screen_name') or '').lstrip('@').lower()
    author_handle = str(((p.get('author') or {}).get('screen_name')) or self_handle or '').lstrip('@').lower()
    is_reply = bool(p.get('in_reply_to_status_id') or reply_to_user or (cid_str and tid and cid_str != tid))
    if is_reply:
        if reply_to_user and author_handle and reply_to_user == author_handle:
            return 'thread_part'
        return 'reply'
    if p.get('quoted'):
        return 'quote'
    return 'original'


def urls(p):
    out = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == 'quoted':
                    continue
                if k in ('expanded_url', 'expanded') and isinstance(v, str) and v not in out:
                    out.append(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk({k: v for k, v in p.items() if k != 'author'})
    return out


def views(v):
    try:
        return int(str(v).replace(',', ''))
    except (TypeError, ValueError):
        return None


def extract_timeline_and_handle(doc):
    """Unwrap nested `data` objects and support both `timeline` and MCP `items` lists."""
    if isinstance(doc, list):
        return None, [x for x in doc if isinstance(x, dict)]
    if not isinstance(doc, dict):
        return None, []

    self_handle = None
    pinned = None
    posts = None

    cur = doc
    for _ in range(5):
        if isinstance(cur.get('user'), dict) and not self_handle:
            self_handle = cur['user'].get('screen_name') or cur['user'].get('username')
        if isinstance(cur.get('pinned'), dict) and pinned is None:
            pinned = cur['pinned']
        for list_key in ('timeline', 'items', 'results', 'tweets'):
            if isinstance(cur.get(list_key), list):
                posts = [x for x in cur[list_key] if isinstance(x, dict)]
                break
        if posts is not None:
            break
        nxt = cur.get('data')
        if isinstance(nxt, dict):
            cur = nxt
        elif isinstance(nxt, list):
            posts = [x for x in nxt if isinstance(x, dict)]
            break
        else:
            break

    items = list(posts or [])
    if pinned:
        pin = dict(pinned)
        pin['_pinned'] = True
        items.insert(0, pin)
    return self_handle, items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+')
    ap.add_argument('--out', required=True)
    ap.add_argument('--metrics-format', action='store_true',
                    help='Emit a social_metrics.py-compatible {window_start, window_end, posts} object')
    ap.add_argument('--account', default=None, help='Override account handle for --metrics-format')
    ap.add_argument('--window-start', default=None, help='ISO-8601 window start for --metrics-format')
    ap.add_argument('--window-end', default=None, help='ISO-8601 window end (exclusive) for --metrics-format')
    ap.add_argument('--observed-at', default=None, help='ISO-8601 observation timestamp for --metrics-format')
    a = ap.parse_args()
    rows, seen = [], set()
    detected_handle = None
    for f in a.files:
        with open(f, encoding='utf-8') as fh:
            doc = json.load(fh)
        self_handle, items = extract_timeline_and_handle(doc)
        if self_handle and not detected_handle:
            detected_handle = self_handle
        for p in items:
            i = str(p.get('tweet_id') or p.get('id') or '')
            if not i or i in seen:
                continue
            seen.add(i)
            t = p.get('text') or ''
            q = p.get('quoted') or {}
            rows.append({
                'id': i,
                'account': a.account or self_handle or detected_handle or 'unknown',
                'url': f'https://x.com/i/status/{i}',
                'created_at': parse_created_at(p.get('created_at')),
                'kind': kind(p, self_handle),
                'pinned': bool(p.get('_pinned')),
                'views': views(p.get('views')),
                'likes': p.get('favorites') if p.get('favorites') is not None else p.get('likes'),
                'replies': p.get('replies'),
                'reposts': p.get('retweets') if p.get('retweets') is not None else p.get('reposts'),
                'quotes': p.get('quotes'),
                'text': t,
                'urls': urls(p),
                'quoted_author': (q.get('author') or {}).get('screen_name') if isinstance(q, dict) else None,
                'has_cost': bool(COST.search(t)),
                'has_time': bool(TIME.search(t)),
                'source_file': f,
            })
    rows.sort(key=lambda r: r['created_at'], reverse=True)
    if a.metrics_format:
        now_iso = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        obs = a.observed_at or now_iso
        valid_ts = sorted(r['created_at'] for r in rows if r.get('created_at'))
        win_start = a.window_start or (valid_ts[0] if valid_ts else now_iso)
        win_end = a.window_end or obs
        if win_end <= win_start:
            dt = datetime.fromisoformat(win_start.replace('Z', '+00:00'))
            win_end = (dt + timedelta(seconds=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
        metrics_posts = [
            {
                'id': r['id'],
                'platform': 'x',
                'account': r['account'],
                'format': 'post',
                'kind': r['kind'] if r['kind'] in ('original', 'reply', 'repost', 'quote') else 'unknown',
                'published_at': r['created_at'],
                'observed_at': obs,
                'views': r['views'],
                'likes': r['likes'],
                'comments': r['replies'],
                'shares': r['reposts'],
            }
            for r in rows if r.get('created_at')
        ]
        payload = {
            'window_start': win_start,
            'window_end': win_end,
            'posts': metrics_posts,
        }
        with open(a.out, 'w', encoding='utf-8') as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
    else:
        with open(a.out, 'w', encoding='utf-8') as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=1)
    print(f'{len(rows)} posts -> {a.out}')


if __name__ == '__main__':
    main()

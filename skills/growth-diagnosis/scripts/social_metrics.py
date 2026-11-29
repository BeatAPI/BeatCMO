#!/usr/bin/env python3
"""Aggregate normalized public posts, preserving nulls and sampling boundaries.

Usage: python3 social_metrics.py input.json --output metrics.json
Input: {window_start, window_end, posts: [...]} ISO timestamps with timezone.
Each post: id, platform, account, format, kind (original/reply/repost/quote/unknown),
published_at, observed_at, views, likes, comments, shares. Numbers or null only.
Only original posts form a baseline. Groups never mix account/platform/format.
window_end is exclusive; metrics are lifetime snapshots, not period increments.
"""
import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median


def _coerce_input(data):
    """Accept either native {window_start, window_end, posts} or a bare list from normalize_x_posts.py."""
    if isinstance(data, list):
        now_dt = datetime.now(timezone.utc)
        now_iso = now_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        adapted = []
        ts_list = []
        for row in data:
            if not isinstance(row, dict):
                continue
            pub = row.get('published_at') or row.get('created_at')
            if not pub:
                continue
            pub_dt = stamp(pub)
            obs = row.get('observed_at') or max(now_dt, pub_dt).strftime('%Y-%m-%dT%H:%M:%SZ')
            ts_list.append(pub_dt)
            raw_kind = str(row.get('kind') or 'unknown').lower()
            norm_kind = raw_kind if raw_kind in ('original', 'reply', 'repost', 'quote') else 'unknown'
            adapted.append({
                'id': str(row.get('id') or ''),
                'platform': row.get('platform') or 'x',
                'account': row.get('account') or 'unknown',
                'format': row.get('format') or 'post',
                'kind': norm_kind,
                'published_at': pub,
                'observed_at': obs,
                'views': row.get('views'),
                'likes': row.get('likes'),
                'comments': row.get('comments') if 'comments' in row else row.get('replies'),
                'shares': row.get('shares') if 'shares' in row else row.get('reposts'),
            })
        if ts_list:
            start_iso = min(ts_list).strftime('%Y-%m-%dT%H:%M:%SZ')
            end_iso = (max(ts_list) + timedelta(seconds=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
        else:
            start_iso = now_iso
            end_iso = (now_dt + timedelta(seconds=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
        return {'window_start': start_iso, 'window_end': end_iso, 'posts': adapted, 'note': 'adapted from normalized post list'}
    return data


def stamp(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('timestamps require timezone')
    return t.astimezone(timezone.utc)


def number(value):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('metrics must be numeric or null; normalize strings first')
    if not math.isfinite(value) or value < 0:
        raise ValueError('metrics must be finite and nonnegative')
    return value


def percentile(values, q):
    if not values:
        return None
    s = sorted(values)
    i = (len(s) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def analyze(data):
    data = _coerce_input(data)
    start, end = stamp(data['window_start']), stamp(data['window_end'])
    if end <= start:
        raise ValueError('window_end must be after start')
    latest, rejected = {}, Counter()
    for post in data['posts']:
        if not all(post.get(k) for k in ['id', 'platform', 'account', 'format', 'kind']):
            raise ValueError('post identity, format and explicit kind are required')
        published, observed = stamp(post['published_at']), stamp(post['observed_at'])
        if observed < published:
            raise ValueError('observation cannot precede publication')
        for k in ['views', 'likes', 'comments', 'shares']:
            number(post.get(k))
        key = (post['platform'], str(post['id']))
        if key in latest:
            if any(post[k] != latest[key][k] for k in ['account', 'kind', 'format', 'published_at']):
                raise ValueError('duplicate post has conflicting identity or classification')
            rejected['duplicate_snapshots'] += 1
            if stamp(latest[key]['observed_at']) >= observed:
                continue
        latest[key] = post
    groups = defaultdict(list)
    for post in latest.values():
        if not start <= stamp(post['published_at']) < end:
            rejected['outside_publication_window'] += 1
        elif post['kind'] != 'original':
            rejected['non_original_or_unknown'] += 1
        else:
            groups[(post['platform'], post['account'], post['format'])].append(post)
    output = []
    for (platform, account, fmt), posts in sorted(groups.items()):
        views = [p['views'] for p in posts if p.get('views') is not None]
        total = sum(views)
        rates = []
        for p in posts:
            counts = [p.get(k) for k in ['likes', 'comments', 'shares']]
            if p.get('views') is not None and p['views'] > 0 and all(x is not None for x in counts):
                rates.append(sum(counts) / p['views'])
        weeks = {stamp(p['published_at']).isocalendar()[:2] for p in posts}
        output.append({
            'platform': platform, 'account': account, 'format': fmt,
            'posts_n': len(posts), 'active_iso_weeks': len(weeks),
            'views_available_n': len(views), 'views_missing_n': len(posts) - len(views),
            'lifetime_views_of_sample_sum': total if views else None,
            'views_median': median(views) if views else None,
            'views_p75_linear': percentile(views, .75),
            'top3_share_of_known_sample_views': sum(sorted(views, reverse=True)[:3]) / total if total > 0 else None,
            'visible_interaction_rate_median': median(rates) if rates else None,
            'interaction_rate_available_n': len(rates),
            'interaction_rate_formula': '(likes+comments+shares)/views; excludes bookmarks and quotes',
            'observation_min': min(stamp(p['observed_at']) for p in posts).isoformat(),
            'observation_max': max(stamp(p['observed_at']) for p in posts).isoformat(),
            'source_ids': [p['id'] for p in posts],
        })
    return {'window_start': data['window_start'], 'window_end': data['window_end'],
            'interpretation': 'Lifetime snapshots of sampled original posts published in this window; not unique reach or window-added views. Compare post age and format separately.',
            'input_note': data.get('note'),
            'input_n': len(data['posts']), 'excluded': dict(rejected), 'groups': output}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('--output')
    args = parser.parse_args()
    result = json.dumps(analyze(json.loads(Path(args.input).read_text())), ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(result + '\n')
    else:
        print(result)

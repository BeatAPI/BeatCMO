#!/usr/bin/env node
/**
 * Create a Meta campaign, ad set, and ads from a JSON config, or safely replace
 * ads inside an existing ad set. Everything created here starts PAUSED: nothing
 * in this script activates live ad spend.
 *
 *   node scripts/campaign.mjs --config my-campaign.json                                        # dry run, no writes
 *   node scripts/campaign.mjs --config my-campaign.json --apply                                # creates campaign/adset/ads PAUSED
 *   node scripts/campaign.mjs --config my-campaign.json --replace-ads <adset_id>               # dry run: verifies ownership & lists all ads
 *   node scripts/campaign.mjs --config my-campaign.json --replace-ads <adset_id> --apply       # creates & verifies new PAUSED ads FIRST, then pauses old ads
 *   node scripts/campaign.mjs --config my-campaign.json --replace-ads <adset_id> --apply --delete-old  # deletes old ads ONLY after new PAUSED ads are verified
 *   (run from skills/paid-ads/)
 *
 * See scripts/campaign.example.json for the config shape, and
 * modes/meta-api.md + references/meta-facts.md for full setup and guardrails.
 *
 * Env:
 *   META_ACCESS_TOKEN (ads_management; META_ADS_TOKEN also accepted)
 *   META_AD_ACCOUNT_ID (optional override/guard; if set, must match config ad_account_id)
 *   META_PAGE_ID (optional Page selector when the token can see multiple Pages)
 */

import { readFileSync, readdirSync, statSync } from 'fs';
import { join, basename, isAbsolute, dirname, resolve } from 'path';

// Marketing API versions expire (v24.0 expired 2026-11-10). Override with
// META_GRAPH_VERSION when Meta retires this default; see references/meta-facts.md.
const GRAPH = `https://graph.facebook.com/${process.env.META_GRAPH_VERSION || 'v26.0'}`;
const TOKEN = process.env.META_ACCESS_TOKEN || process.env.META_ADS_TOKEN;

// ---------------------------------------------------------------- args

const argv = process.argv.slice(2);

function flag(name) {
  const i = argv.indexOf(name);
  if (i === -1) return null;
  const v = argv[i + 1];
  return v && !v.startsWith('--') ? v : true;
}

const APPLY = argv.includes('--apply');
const DELETE_OLD = argv.includes('--delete-old');
const CONFIG_PATH = flag('--config');
const REPLACE_ADSET = flag('--replace-ads');

function die(msg) {
  console.error(`\n  ${msg}\n`);
  process.exit(2);
}

if (!TOKEN) die('META_ACCESS_TOKEN not set (a system-user token with ads_management). See modes/meta-api.md.');
if (!CONFIG_PATH || CONFIG_PATH === true) die('--config <file.json> is required.');

const cfg = JSON.parse(readFileSync(CONFIG_PATH, 'utf8'));
const CONFIG_DIR = dirname(resolve(CONFIG_PATH));

// ---------------------------------------------------------------- config validation

for (const k of ['ad_account_id', 'campaign', 'adset', 'creative']) {
  if (!cfg[k]) die(`config is missing "${k}"`);
}
if (!String(cfg.ad_account_id).startsWith('act_')) die('ad_account_id must start with "act_"');

const ENV_AD_ACCOUNT = process.env.META_AD_ACCOUNT_ID;
if (ENV_AD_ACCOUNT && ENV_AD_ACCOUNT !== cfg.ad_account_id) {
  die(`META_AD_ACCOUNT_ID (${ENV_AD_ACCOUNT}) does not match config ad_account_id (${cfg.ad_account_id}). Aborting before any API call.`);
}

const AD_ACCOUNT = ENV_AD_ACCOUNT || cfg.ad_account_id;
const budget = cfg.adset.daily_budget;

// Budgets are in the account's MINOR currency unit: 3000 = $30.00 in USD.
if (!Number.isInteger(budget) || budget < 100 || budget > 1_000_00) {
  die(`adset.daily_budget must be an integer in MINOR units (cents) between 100 and 100000.\n`
    + `  Got: ${JSON.stringify(budget)}. For $30.00/day use 3000.`);
}

const guards = (cfg.copy_guards || []).map((g) => ({ name: g.name, re: new RegExp(g.pattern, g.flags || 'i') }));
const COPY = [cfg.creative.message, cfg.creative.headline, cfg.creative.description].filter(Boolean);

function checkCopy() {
  const hits = [];
  for (const g of guards) {
    for (const text of COPY) {
      if (g.re.test(text)) hits.push(`${g.name}: "${text.slice(0, 60)}"`);
    }
  }
  return hits;
}

// ---------------------------------------------------------------- graph

async function graph(pathOrUrl, { method = 'GET', body } = {}) {
  let url;
  if (/^https?:\/\//i.test(pathOrUrl)) {
    const parsed = new URL(pathOrUrl);
    if (parsed.origin.toLowerCase() !== 'https://graph.facebook.com') {
      throw new Error(`Refusing to send Meta access token to non-Meta origin: ${parsed.origin}`);
    }
    url = parsed.toString();
  } else {
    url = `${GRAPH}/${pathOrUrl}`;
  }
  const init = { method, headers: { Authorization: `Bearer ${TOKEN}` } };
  if (body) {
    init.headers['Content-Type'] = 'application/json';
    init.body = JSON.stringify(body);
  }
  const res = await fetch(url, init);
  const json = await res.json().catch(() => ({}));
  if (!res.ok) {
    const e = json.error || {};
    throw new Error(`${res.status} ${e.message || JSON.stringify(json).slice(0, 300)}`
      + (e.error_user_msg ? ` | ${e.error_user_msg}` : ''));
  }
  return json;
}

function images() {
  const dir = isAbsolute(cfg.creative.image_dir)
    ? cfg.creative.image_dir
    : join(CONFIG_DIR, cfg.creative.image_dir);
  if (!statSync(dir, { throwIfNoEntry: false })?.isDirectory()) die(`creative.image_dir not found: ${dir}`);
  const files = readdirSync(dir).filter((f) => /\.(jpe?g|png)$/i.test(f)).sort();
  if (!files.length) die(`no .jpg/.png files in ${dir}`);
  return files.map((f) => ({ file: join(dir, f), name: basename(f).replace(/\.[^.]+$/, '') }));
}

function normalizeActId(raw) {
  if (!raw) return '';
  const s = String(raw).trim();
  return s.startsWith('act_') ? s : `act_${s}`;
}

/**
 * Safety rule 1: Verify the target adsetId belongs to the configured META_AD_ACCOUNT_ID
 * before reading/modifying any ads in it.
 */
async function verifyAdsetOwnership(adsetId) {
  const adset = await graph(`${adsetId}?fields=id,name,account_id,campaign_id,status`);
  const ownerAct = normalizeActId(adset.account_id);
  if (!adset.account_id || ownerAct !== AD_ACCOUNT) {
    throw new Error(
      `Ad set ${adsetId} belongs to ${ownerAct || 'unknown account'}, not configured ${AD_ACCOUNT}. Refusing to modify.`
    );
  }
  return adset;
}

/**
 * Safety rule 2: Paginate ALL ads in the ad set by following paging.next until exhausted.
 */
async function listAllAdsInAdset(adsetId) {
  const all = [];
  let nextUrl = `${adsetId}/ads?fields=id,name,status&limit=100`;
  const seenUrls = new Set();
  const seenCursors = new Set();
  while (nextUrl) {
    if (seenUrls.has(nextUrl)) {
      throw new Error(`Pagination loop detected while listing ads in ${adsetId}: repeated cursor URL`);
    }
    if (/^https?:\/\//i.test(nextUrl)) {
      const after = new URL(nextUrl).searchParams.get('after');
      if (after) {
        if (seenCursors.has(after)) {
          throw new Error(`Pagination loop detected while listing ads in ${adsetId}: repeated cursor "${after}"`);
        }
        seenCursors.add(after);
      }
    }
    seenUrls.add(nextUrl);
    const page = await graph(nextUrl);
    if (Array.isArray(page.data)) {
      all.push(...page.data);
    }
    nextUrl = page.paging?.next || null;
  }
  return all;
}

// ---------------------------------------------------------------- check

async function check(showNext = true) {
  console.log('\n  check: no writes\n');

  const me = await graph('me?fields=id,name');
  console.log(`  token identity      : ${me.name || me.id}`);

  const acct = await graph(`${AD_ACCOUNT}?fields=name,account_status,currency,timezone_name`);
  console.log(`  ad account          : ${acct.name} (${acct.currency}, ${acct.timezone_name})`);
  console.log(`  account status      : ${acct.account_status}${acct.account_status === 1 ? ' (active)' : ' (NOT active)'}`);

  const pages = (await graph('me/accounts?fields=id,name').catch(() => ({ data: [] }))).data || [];
  console.log(`  pages available     : ${pages.length}`);
  for (const p of pages) console.log(`      ${p.id}  ${p.name}`);

  const imgs = images();
  console.log(`  creative images     : ${imgs.length} in ${cfg.creative.image_dir}`);

  const hits = checkCopy();
  console.log(`  copy guards         : ${hits.length ? 'FAIL' : `clean (${guards.length} checked)`}`);
  for (const h of hits) console.log(`      ${h}`);

  console.log(`  daily budget        : ${(budget / 100).toFixed(2)} ${acct.currency}`);
  console.log(`  category            : ${(cfg.campaign.special_ad_categories || []).join(', ') || 'none'}`);
  if (showNext) console.log('\n  next: --apply (creates everything PAUSED)\n');

  if (hits.length) die('copy guard failed: fix the copy before applying');
  return { pages };
}

// ---------------------------------------------------------------- create

async function uploadImage(file) {
  const form = new FormData();
  form.append('filename', new Blob([readFileSync(file)]), basename(file));
  const res = await fetch(`${GRAPH}/${AD_ACCOUNT}/adimages`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${TOKEN}` },
    body: form,
  });
  const json = await res.json();
  if (!res.ok) throw new Error(`image upload: ${JSON.stringify(json.error || json).slice(0, 200)}`);
  return Object.values(json.images)[0].hash;
}

function creativeBody(pageId, hash, name) {
  const link = new URL(cfg.creative.link);
  for (const [k, v] of Object.entries(cfg.creative.utm || {})) link.searchParams.set(k, v);
  link.searchParams.set('utm_content', name);

  return {
    name,
    object_story_spec: {
      page_id: pageId,
      link_data: {
        image_hash: hash,
        link: link.toString(),
        message: cfg.creative.message,
        name: cfg.creative.headline,
        description: cfg.creative.description,
        call_to_action: { type: cfg.creative.call_to_action || 'LEARN_MORE' },
      },
    },
  };
}

async function makeAndVerifyPausedAd(pageId, adsetId, img) {
  const hash = await uploadImage(img.file);
  const creative = await graph(`${AD_ACCOUNT}/adcreatives`, {
    method: 'POST',
    body: creativeBody(pageId, hash, img.name),
  });
  const ad = await graph(`${AD_ACCOUNT}/ads`, {
    method: 'POST',
    body: {
      name: img.name,
      adset_id: adsetId,
      creative: { creative_id: creative.id },
      status: 'PAUSED',
    },
  });
  if (!ad?.id) {
    throw new Error(`Meta did not return an ad ID for ${img.name}`);
  }
  const verified = await graph(`${ad.id}?fields=id,name,status,adset_id`);
  if (verified.id !== ad.id || verified.status !== 'PAUSED' || !verified.adset_id || String(verified.adset_id) !== String(adsetId)) {
    throw new Error(
      `Replacement ad ${ad.id} verification failed (expected PAUSED in ad set ${adsetId}, got status=${verified.status || 'unknown'}, adset_id=${verified.adset_id || 'missing'})`
    );
  }
  console.log(`    ad ${ad.id}  ${img.name} (verified PAUSED)`);
  return ad.id;
}

function pickPage(pages) {
  const id = process.env.META_PAGE_ID || cfg.page_id || pages[0]?.id;
  if (!id) die('no Page available: an ad must run from a Page');
  return id;
}

async function apply() {
  const { pages } = await check();
  const pageId = pickPage(pages);
  console.log(`  using page          : ${pageId}\n`);

  console.log('  creating campaign (PAUSED)...');
  const campaign = await graph(`${AD_ACCOUNT}/campaigns`, {
    method: 'POST',
    body: {
      name: cfg.campaign.name,
      objective: cfg.campaign.objective,
      status: 'PAUSED',
      special_ad_categories: cfg.campaign.special_ad_categories || [],
      buying_type: 'AUCTION',
      is_adset_budget_sharing_enabled: false,
    },
  });
  console.log(`    campaign ${campaign.id}`);

  console.log('  creating ad set (PAUSED)...');
  const adset = await graph(`${AD_ACCOUNT}/adsets`, {
    method: 'POST',
    body: {
      name: cfg.adset.name,
      campaign_id: campaign.id,
      status: 'PAUSED',
      daily_budget: budget,
      billing_event: 'IMPRESSIONS',
      bid_strategy: cfg.adset.bid_strategy || 'LOWEST_COST_WITHOUT_CAP',
      optimization_goal: cfg.adset.optimization_goal || 'OFFSITE_CONVERSIONS',
      ...(cfg.adset.pixel_id
        ? { promoted_object: { pixel_id: cfg.adset.pixel_id, custom_event_type: cfg.adset.custom_event_type || 'LEAD' } }
        : {}),
      targeting: cfg.adset.targeting,
    },
  });
  console.log(`    adset ${adset.id}`);

  const made = [];
  for (const img of images()) made.push(await makeAndVerifyPausedAd(pageId, adset.id, img));

  console.log(`\n  done: campaign ${campaign.id}, ${made.length} ads, ALL PAUSED.`);
  console.log('  Before enabling: check ad previews per placement and turn off');
  console.log('  Advantage+ creative enhancements in Ads Manager.\n');
}

// Dry run for --replace-ads: verifies ad set ownership, paginates all ads, writes nothing.
async function checkReplace(adsetId) {
  await check(false);
  const adset = await verifyAdsetOwnership(adsetId);
  const existing = await listAllAdsInAdset(adsetId);
  const oldAction = DELETE_OLD ? 'DELETE' : 'PAUSE';
  console.log(`  verified ad set     : ${adset.id} (${adset.name || 'unnamed'}) belongs to ${AD_ACCOUNT}`);
  console.log(`  --replace-ads ${adsetId}: found ${existing.length} existing ad(s) across all pages:`);
  for (const ad of existing) console.log(`      ${ad.id}  ${ad.name} (${ad.status})`);
  console.log(`\n  Dry run complete — nothing modified.`);
  console.log(`  With --apply: creates & verifies ${images().length} replacement ad(s) in PAUSED status FIRST, then ${oldAction}S the ${existing.length} old ad(s).\n`);
}

/**
 * Safe ad replacement:
 *   1. Verify adsetId belongs to AD_ACCOUNT.
 *   2. Paginate ALL existing ads in adsetId (follow paging.next).
 *   3. Create & verify ALL new replacement ads in PAUSED status FIRST.
 *   4. ONLY after all new ads succeed, PAUSE old ads by default (or DELETE only if --delete-old).
 */
async function replaceAds(adsetId) {
  const { pages } = await check(false);
  const pageId = pickPage(pages);

  const adset = await verifyAdsetOwnership(adsetId);
  console.log(`  verified ad set     : ${adset.id} (${adset.name || 'unnamed'}) belongs to ${AD_ACCOUNT}`);

  const existing = await listAllAdsInAdset(adsetId);
  const existingIds = new Set(existing.map((a) => a.id));
  console.log(`  existing ads found  : ${existing.length} (paginated)`);

  console.log('\n  step 1/2: uploading & verifying replacement ads (PAUSED) BEFORE touching existing ads...');
  const createdIds = [];
  for (const img of images()) {
    const newId = await makeAndVerifyPausedAd(pageId, adsetId, img);
    createdIds.push(newId);
  }

  console.log(`\n  all ${createdIds.length} replacement ad(s) created and verified PAUSED.`);
  if (DELETE_OLD) {
    console.log(`  step 2/2: --delete-old passed — deleting ${existing.length} previous ad(s)...`);
    for (const ad of existing) {
      if (createdIds.includes(ad.id)) continue;
      await graph(ad.id, { method: 'DELETE' });
      console.log(`    deleted ${ad.id}  ${ad.name}`);
    }
  } else {
    console.log(`  step 2/2: pausing ${existing.length} previous ad(s) (pass --delete-old to delete instead)...`);
    for (const ad of existing) {
      if (createdIds.includes(ad.id) || !existingIds.has(ad.id)) continue;
      await graph(ad.id, { method: 'POST', body: { status: 'PAUSED' } });
      console.log(`    paused ${ad.id}  ${ad.name}`);
    }
  }

  console.log('\n  creative replacement complete. New ads remain PAUSED until a human reviews previews and enables them.\n');
}

if (REPLACE_ADSET === true) die('--replace-ads needs an ad set id: --replace-ads <adset_id> [--apply] [--delete-old].');
const run = REPLACE_ADSET
  ? (APPLY ? replaceAds(REPLACE_ADSET) : checkReplace(REPLACE_ADSET))
  : APPLY ? apply() : check();
run.catch((e) => { console.error(`\n  error: ${e.message}\n`); process.exit(1); });

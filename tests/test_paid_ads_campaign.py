"""Tests for safe Meta Ads replacement in skills/paid-ads/scripts/campaign.mjs."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN_MJS = ROOT / "skills" / "paid-ads" / "scripts" / "campaign.mjs"
EXAMPLE_JSON = ROOT / "skills" / "paid-ads" / "scripts" / "campaign.example.json"


MOCK_LOADER = r"""
import { readFileSync, writeFileSync } from 'fs';

const stateFile = process.env.MOCK_META_STATE;
const logFile = process.env.MOCK_META_LOG;
const state = JSON.parse(readFileSync(stateFile, 'utf8'));
const calls = [];

function record(entry) {
  calls.push(entry);
  writeFileSync(logFile, JSON.stringify(calls, null, 2));
}

let createdCounter = 0;

globalThis.fetch = async (urlStr, init = {}) => {
  const method = (init.method || 'GET').toUpperCase();
  let body = null;
  if (typeof init.body === 'string') {
    try { body = JSON.parse(init.body); } catch { body = init.body; }
  }
  record({ method, url: String(urlStr), body });

  const u = new URL(String(urlStr));
  const path = u.pathname.replace(/^\/v\d+\.\d+\//, '');

  const ok = (obj) => new Response(JSON.stringify(obj), { status: 200, headers: { 'Content-Type': 'application/json' } });
  const err = (status, message) => new Response(JSON.stringify({ error: { message } }), { status, headers: { 'Content-Type': 'application/json' } });

  if (path === 'me') return ok({ id: 'sys_1', name: 'BeatCMO Test System User' });
  if (path === 'act_123') return ok({ name: 'Northpeak AI Ads', account_status: 1, currency: 'USD', timezone_name: 'America/Los_Angeles' });
  if (path === 'me/accounts') return ok({ data: [{ id: 'page_1', name: 'Northpeak AI' }] });

  if (path === 'adset_target') {
    return ok({
      id: 'adset_target',
      name: 'US SaaS Ops',
      account_id: state.adset_account_id || '123',
      campaign_id: 'camp_1',
      status: 'PAUSED',
    });
  }

  if (path === 'adset_target/ads') {
    const pageNum = u.searchParams.get('after') === 'cursor_page_2' ? 2 : 1;
    if (pageNum === 1) {
      return ok({
        data: state.page1_ads || [],
        paging: state.page2_ads?.length
          ? { next: `${u.origin}${u.pathname}?fields=id,name,status&limit=100&after=cursor_page_2` }
          : undefined,
      });
    }
    return ok({ data: state.page2_ads || [] });
  }

  if (path === 'act_123/adimages' && method === 'POST') {
    if (state.fail_on_upload) return err(500, 'Simulated upload failure');
    return ok({ images: { 'creative.png': { hash: 'hash_' + (++createdCounter) } } });
  }

  if (path === 'act_123/adcreatives' && method === 'POST') {
    return ok({ id: 'cre_' + createdCounter });
  }

  if (path === 'act_123/ads' && method === 'POST') {
    if (state.fail_on_second_ad && createdCounter >= 2) {
      return err(400, 'Simulated ad creation failure on variant 2');
    }
    const newId = 'new_ad_' + createdCounter;
    return ok({ id: newId });
  }

  if (path.startsWith('new_ad_') && method === 'GET') {
    const respObj = { id: path, name: path, status: state.verify_status || 'PAUSED' };
    if (!state.omit_verify_adset_id) {
      respObj.adset_id = state.verify_adset_id || 'adset_target';
    }
    return ok(respObj);
  }

  if (path.startsWith('old_ad_') && (method === 'POST' || method === 'DELETE')) {
    return ok({ success: true });
  }

  return err(404, 'Unhandled mock path: ' + method + ' ' + path);
};
"""


@unittest.skipUnless(shutil.which("node"), "node is required for Meta campaign.mjs tests")
class PaidAdsCampaignSafetyTest(unittest.TestCase):
    def _setup_workspace(self, state: dict):
        tmp = Path(tempfile.mkdtemp())
        img_dir = tmp / "creative-out"
        img_dir.mkdir()
        (img_dir / "variant-a.png").write_bytes(b"\x89PNG\r\n\x1a\nfakeA")
        (img_dir / "variant-b.png").write_bytes(b"\x89PNG\r\n\x1a\nfakeB")

        cfg = json.loads(EXAMPLE_JSON.read_text(encoding="utf-8"))
        cfg["creative"]["image_dir"] = str(img_dir)
        cfg_path = tmp / "campaign.json"
        cfg_path.write_text(json.dumps(cfg), encoding="utf-8")

        loader_path = tmp / "mock-fetch.mjs"
        loader_path.write_text(MOCK_LOADER, encoding="utf-8")

        state_path = tmp / "state.json"
        state_path.write_text(json.dumps(state), encoding="utf-8")
        log_path = tmp / "calls.json"
        log_path.write_text("[]", encoding="utf-8")
        return tmp, cfg_path, loader_path, state_path, log_path

    def _run(self, extra_args: list[str], state: dict, extra_env: dict | None = None):
        _, cfg_path, loader_path, state_path, log_path = self._setup_workspace(state)
        env = {
            **os.environ,
            "META_ACCESS_TOKEN": "test_token_fake",
            "META_AD_ACCOUNT_ID": "act_123",
            "MOCK_META_STATE": str(state_path),
            "MOCK_META_LOG": str(log_path),
        }
        if extra_env:
            env.update(extra_env)
        proc = subprocess.run(
            ["node", "--import", str(loader_path), str(CAMPAIGN_MJS), "--config", str(cfg_path), *extra_args],
            capture_output=True,
            text=True,
            env=env,
        )
        calls = json.loads(log_path.read_text(encoding="utf-8"))
        return proc, calls

    def test_example_config_is_clean_saas(self):
        raw = EXAMPLE_JSON.read_text(encoding="utf-8")
        self.assertIn("Northpeak AI | US Free Trial | Search & Social", raw)
        self.assertIn("https://northpeak.example/demo", raw)
        for banned in ("hartline", "Dallas", "water heater", "plumber"):
            self.assertNotIn(banned.lower(), raw.lower())

    def test_rejects_adset_belonging_to_different_account(self):
        proc, calls = self._run(
            ["--replace-ads", "adset_target", "--apply"],
            state={"adset_account_id": "other_acct", "page1_ads": [{"id": "old_ad_1", "name": "Old 1", "status": "ACTIVE"}]},
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("belongs to act_other_acct", proc.stderr)
        mutating = [c for c in calls if c["method"] in ("POST", "DELETE")]
        self.assertEqual(mutating, [], "Must not create, pause, or delete anything when ownership check fails")

    def test_paginates_all_ads_creates_paused_first_then_pauses_old_by_default(self):
        page1 = [{"id": f"old_ad_{i}", "name": f"Old {i}", "status": "ACTIVE"} for i in range(1, 51)]
        page2 = [{"id": "old_ad_51", "name": "Old 51", "status": "ACTIVE"}, {"id": "old_ad_52", "name": "Old 52", "status": "ACTIVE"}]
        proc, calls = self._run(
            ["--replace-ads", "adset_target", "--apply"],
            state={"adset_account_id": "123", "page1_ads": page1, "page2_ads": page2},
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

        # Verify zero DELETE calls happened without --delete-old
        deletes = [c for c in calls if c["method"] == "DELETE"]
        self.assertEqual(deletes, [])

        # Verify both new ads were created AND verified BEFORE any old_ad_ was paused
        first_old_pause_idx = next(i for i, c in enumerate(calls) if c["method"] == "POST" and "/old_ad_" in c["url"])
        last_new_verify_idx = max(i for i, c in enumerate(calls) if c["method"] == "GET" and "/new_ad_" in c["url"])
        self.assertLess(last_new_verify_idx, first_old_pause_idx)

        paused_old = [c for c in calls if c["method"] == "POST" and "/old_ad_" in c["url"] and c["body"] == {"status": "PAUSED"}]
        self.assertEqual(len(paused_old), 52, "Must paginate past 50 and pause all 52 old ads")

    def test_abort_on_new_ad_failure_leaves_old_ads_untouched(self):
        proc, calls = self._run(
            ["--replace-ads", "adset_target", "--apply", "--delete-old"],
            state={
                "adset_account_id": "123",
                "page1_ads": [{"id": "old_ad_1", "name": "Live Winner", "status": "ACTIVE"}],
                "fail_on_second_ad": True,
            },
        )
        self.assertNotEqual(proc.returncode, 0)
        old_mutations = [c for c in calls if "/old_ad_" in c["url"] and c["method"] in ("POST", "DELETE")]
        self.assertEqual(old_mutations, [], "Old live ads must NEVER be paused or deleted if replacement creation fails")

    def test_abort_when_readback_omits_adset_id(self):
        proc, calls = self._run(
            ["--replace-ads", "adset_target", "--apply"],
            state={
                "adset_account_id": "123",
                "page1_ads": [{"id": "old_ad_1", "name": "Live Winner", "status": "ACTIVE"}],
                "omit_verify_adset_id": True,
            },
        )
        self.assertNotEqual(proc.returncode, 0)
        old_mutations = [c for c in calls if "/old_ad_" in c["url"] and c["method"] in ("POST", "DELETE")]
        self.assertEqual(old_mutations, [], "Must abort without touching old ads if read-back omits adset_id")

    def test_delete_old_flag_deletes_only_after_new_ads_verified(self):
        proc, calls = self._run(
            ["--replace-ads", "adset_target", "--apply", "--delete-old"],
            state={
                "adset_account_id": "123",
                "page1_ads": [{"id": "old_ad_1", "name": "Old 1", "status": "ACTIVE"}],
            },
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        last_new_verify_idx = max(i for i, c in enumerate(calls) if c["method"] == "GET" and "/new_ad_" in c["url"])
        delete_indices = [i for i, c in enumerate(calls) if c["method"] == "DELETE" and "/old_ad_1" in c["url"]]
        self.assertEqual(len(delete_indices), 1)
        self.assertLess(last_new_verify_idx, delete_indices[0])


if __name__ == "__main__":
    unittest.main()

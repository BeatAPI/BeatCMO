## Summary

- What changed and why?

## Checklist

- [ ] `bash _system/scripts/doctor.sh` passes
- [ ] `python3 -m unittest discover -s tests -v` passes
- [ ] `bash tests/install_path_test.sh` and `bash tests/hooks_test.sh` pass
- [ ] `bash _system/scripts/check_banned.sh .` passes (`banned-terms OK`)
- [ ] If `_system/scripts/` changed, synced identical copies to `skills/start-here/scripts/`
- [ ] No secrets, `.env` files, real ad account IDs, or private client paths committed

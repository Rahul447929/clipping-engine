# poster

Phase 4: posting automation.

Posts human-approved clips through official APIs only (no browser automation).

- Instagram: Graph API (Reels), using a signed URL from Supabase Storage.
- YouTube: Data API v3 resumable uploads once the compliance audit is approved. Until then it prepares
  files, titles, descriptions and tags for manual upload in YouTube Studio (`posts.status = 'manual_upload'`).
- The database only allows `posts` rows for clips with `approval_status = 'approved'`.
- Deletes the clip from Supabase Storage after posting. Also pulls daily stats into `metrics`.
- Runs on GitHub Actions (free).

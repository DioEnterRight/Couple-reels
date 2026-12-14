# Instagram auto-post — one-time setup (about 20 minutes)

How it runs: `daily reels` renders the next day's 4 reels from 14:05 India time (~19 h before the first post) → `post to instagram` (every 10 min + on the dot via `clock`) posts one at
**21:30, 22:40, 23:50 and 01:00** (4 a night; a festival week with more reels: every 35 min) (night; the ones after midnight belong to the evening before) (each run the next reel not posted yet) on @FlatFrameDocs, each with its Hinglish caption from
`content/<date>/captions.json`. Each posted reel is marked on its GitHub Release (`posted-NN.json`), so nothing posts twice.
Music is baked in (original, made in code - `tools/music.py`). Instagram's own music library can't be added through the
API; if you want a trending Instagram sound instead, set `data/music.json` `"enabled": false` and add it in the app.

You need two GitHub secrets: **`IG_ACCESS_TOKEN`** and **`IG_USER_ID`**
(repo → Settings → Secrets and variables → Actions → New repository secret).
Plus **`GEMINI_API_KEY`** for the voices (aistudio.google.com → Get API key). Each reel is ONE Gemini request (the
whole scene as a two-voice dialogue), so the free tier (about 10 requests a day) covers the 2 daily reels; if a cut does
not check out, the reel falls back to the free edge-tts voices.

## Way A — recommended (works with a PRIVATE repo, token never expires)
Uses Facebook Login: the MP4 is uploaded straight from GitHub to Meta.
1. **Instagram → Professional account** (Creator or Business): Instagram app → Settings → Account type and tools.
2. **Link it to a Facebook Page** (create a simple Page if you have none): Page settings → Linked accounts → Instagram.
3. **developers.facebook.com → My Apps → Create app** → type *Business* (or the use case "Manage messaging & content on
   Instagram"). Add the products **Instagram** (API setup with Facebook login) and **Facebook Login for Business**.
   The app can stay in Development mode: you are its admin, so it may post to your own account.
4. **Tools → Graph API Explorer**: choose your app → *Get User Access Token* with the permissions
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`
   → Generate → allow your Page and Instagram account.
5. Make it long-lived: open the token in **Access Token Debugger** → *Extend Access Token* → copy the new token.
6. Paste the long-lived token back into Graph API Explorer and run ONE query:
   `me/accounts?fields=id,name,access_token,instagram_business_account`
   → your Page's **`access_token`** (a Page token made from a long-lived user token normally does not expire) and
   `instagram_business_account.id` (the **`IG_USER_ID`**), both in the same answer.
7. Save them straight into GitHub (never in a chat or a file): Page token → **`IG_ACCESS_TOKEN`**, number → **`IG_USER_ID`**.

## Way B — simpler token, but the repo must be PUBLIC
Uses Instagram Login; Meta downloads the video from the public GitHub Release link.
1. Instagram → Professional account (no Facebook Page needed).
2. Meta app → product **Instagram** → *API setup with Instagram login* → add your Instagram account → **Generate token**
   (starts with `IG`, lasts 60 days — set a reminder to generate a new one before it runs out).
3. `IG_USER_ID` = the `user_id` shown there (or run `GET https://graph.instagram.com/me?fields=user_id` with the token).
4. Make the repo public (Settings → General → Danger zone → Change visibility).

## Test before the first real post
Actions → **post to instagram** → Run workflow → date `2026-12-04`, slot `01`, tick **dry run** → it prints the
file and caption without posting. Untick dry run to post that one reel now.

## Switches
- Stop auto-posting (keep rendering): repo variable `IG_AUTOPOST` = `off` (Settings → Secrets and variables →
  Actions → Variables). Delete it (or set `on`) to resume.
- Post one reel by hand: Run workflow with date + slot.
- Change post times: the two `cron` lines in `.github/workflows/post.yml` (UTC; India = UTC + 5:30).
- Change a caption: edit `content/<date>/captions.json` (max 2,200 characters).

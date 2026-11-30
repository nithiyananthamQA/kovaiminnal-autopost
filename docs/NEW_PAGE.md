# NEW PAGE - open this FIRST when the owner says "pudhu oor" or "ella news"

Owner 30 Nov 2026: one new page every second day, fast; nothing is made and then thrown away or moved; nothing needed is called waste.
Claude: read this file, do every "Claude" line at once, give the owner only the "OWNER" lines, all of them in ONE list. No keys in this file
(the repository is public): keys are in `.env` (never printed).

Two kinds of page, never mixed:

| | A. Power-cut page ("pudhu oor") | B. Full-news page ("ella news") |
|---|---|---|
| Facebook page, Instagram | new | new |
| Meta app + bot + token | **common** power-cut app + bot (made for Salem, 1809521210337728) | new |
| Apps Script + Sheet | **common** (made for Salem; page = the key's ending `.<key>`) | new |
| Gemini, Groq, NVIDIA | **common** Set 2 (`POWERCUT_*`) | new set (`<CITY>_*`) - see "Rules" |
| Cloudflare (jobs, pictures, timer) | **fashion freelance, every page** | **fashion freelance, every page** |
| Video storage | **common** R2 `powercut-media` | own folder / bucket on fashion freelance |
| Where the jobs run | Cloudflare only, never GitHub Actions | Cloudflare only |

Kovai + Chennai = app "Minnal Pages" + minnal-bot (they stay as they are).

## Pick the city (Claude, 5 minutes)
`python3 tools/city_supply.py` = days with a notice that could be posted, from the papers' full day-by-day lists (every small town).
Last result: table at the end. Never measure with a Google search by district name.

## A. Power-cut page

**A0. Claude, before the owner does anything**
1. `districts/districts.json` `<key>`: name_ta, name_en, handle `<key>_minnal`, ig_name `<City> Minnal | Power Cut`, ig_bio (max 150), fb_name,
   fb_intro, `dinamalar` = Dinamalar's own spelling. Pictures exist: `districts/<key>/upload/` (else `tools/make_brand.py --districts <key>`).
2. Paper addresses: `dinamalar.com/news/tamil-nadu-district-news-<dinamalar>` must answer 200. Dinamani's place is in its home page
   (`all-editions/edition-X/Y`); when it is not `edition-<dinamalar>/<dinamalar>` put it in PAGE `"dinamani": "edition-X/Y"`
   (Thoothukudi = edition-thirunelveli/tuticorin, Thanjavur = edition-trichy/tanjore, Madurai = edition-madurai/madurai,
   Dindigul = edition-madurai/dindigul, Virudhunagar = edition-madurai/virudhunagar, Ramanathapuram = edition-madurai/ramanathapuram,
   Tirunelveli = edition-thirunelveli/thirunelveli, Trichy = edition-trichy/trichy, Vellore = edition-chennai/vellore).
3. `tools/make_page.py`: PAGE (jobs POWERCUT_JOBS, own_token, handle, fb_page_id "", ig_user_id "", live False), **AREAS = every taluk and
   small town of the district, as Chennai has** (ta / en / section / roads), CITY_LOOK. If the reference runs the district: `tools/ref_lists.py`.
   **Towns check (owner 30 Nov, every city): no small town left out, no wrong town added.**
   - [ ] official names: taluks, municipalities, town panchayats, unions (Tamil Wikipedia page of the district) + the city's own areas
   - [ ] `python3 tools/city_supply.py` then `... towns <key>`: take the names only this district's notices have, leave the shared ones out
   - [ ] no name that another Minnal page already has; no generic name (புதுப்பட்டி, கோவில்பட்டி, மீனாட்சிபுரம் ...); `section` = only names no other district has
   - [ ] `... replay <key> <copy>`: WRONG must be empty (other districts' notices refused) and MISSED empty (its own found)
   Madurai (30 Nov): 252 names; replay of 337 real notices: 0 wrong, 0 missed (5 were printed on the day itself).
4. Place tags: `districts/locations.json` (Facebook place ids; empty = no tag).
5. `python3 tools/make_page.py <key> <scratch>/<key>` → its tests pass → run its finder once (read only, 3 minutes) → full Kovai tests → commit.

**A1. Facebook page** - Claude makes it in Chrome (PAGE_SETUP.md part A, at most one a day). OWNER: in the "Add an existing Page" dialog tick
the terms + Add Page (the terms are the owner's; Claude's click is refused).

**A2. Instagram** - OWNER, phone: profile → username on top → Add Instagram account → Create new account → same login → `<key>_minnal` → picture,
name, bio from `districts/<key>/upload/instagram_details.txt` → Professional → Business → News & media website. Claude never touches Instagram.

**A3. Connect** - OWNER in two popups (Minnal Media → Instagram profiles → Add; Pages → the page → Connected assets → Instagram).
Claude: System users → the power-cut bot → Assign assets: the Facebook page + the Instagram (Content, Community activity, Insights).
No new token: the bot's token never expires and is not limited to fixed pages (proved 30 Nov: Madurai appeared in `me/accounts` at once).

**A4. Nothing else is made.** Apps Script "Power Cut bridge": 36 districts are in it, pasted and deployed 30 Nov 18:58, tested live. BRIDGE_KEY = `POWERCUT_BRIDGE_KEY` + `.<key>`.
Check: `?action=queue` answers ok with it. Ids into PAGE, commit.

**A5. Cloudflare job** - Claude: add the page to the power-cut runner, one dry run. **No GitHub repository, no GitHub secrets.**

**A6.** Claude: sample reel → OWNER: OK → live → first real post watched on Instagram + Facebook → table below + memory updated.

## B. Full-news page - everything new
1. Facebook page, Instagram, connect = A1-A3, but a NEW app `<City> Pages` + `<key>-bot` + token (PAGE_SETUP.md parts D, E).
2. NEW Sheet + Drive folder + Apps Script + key (PAGE_SETUP.md part F). 3. NEW `<CITY>_*` AI lines in `.env` (see Rules). 4. PAGE without `jobs`;
   texts of the news kind. 5. Jobs on Cloudflare (fashion freelance). 6. Sample reel → OK → live.

## C. A power-cut page becomes full news
Owner 30 Nov: "may be power cut la irunthu ellam news poda sonna pudhusa create panna solli panni tharen." So: ask the owner for the new set
(B1 app + bot + token, B2, B3), PAGE without `jobs`, new texts, then switch. The Facebook page and the Instagram stay.

## Rules
- At most one new Facebook page and one new Instagram a day; one page every second day. Any Meta warning: stop, 24-48 hours.
- Groq's policy forbids several accounts to pass its limits, Google and Cloudflare forbid going around limits (read 30 Nov). Tell the owner before
  a new AI set is made; the owner decides.
- GitHub: never plan new GitHub Actions work (a friend's account was suspended). Push = the owner.
- A power cut is posted only BEFORE its day. Same cut from a second paper = duplicate.
- Voice = free Anbu. Every sample reel goes to the owner first. Answers: Tanglish, full, simple points, no talk in between.

## Mistakes already made - never again
- District spelling: our key is not always the paper's (7 districts) → Dinamalar 404 and the posting gate refused its own news. A0.2.
- City chosen from a Google count (Tiruvallur "0") → wrong. Use tools/city_supply.py.
- Salem's held cuts were only fixed in a job Salem does not run → every fix is checked in the job THAT page runs.
- `allnews.from_google` always adds "when:2d": no 30-day count with it.
- News18 pages do not open from GitHub; the same cuts come from the other papers.
- A paper's own wrong date ("சனிக்கிழமை (நவ.19)") is refused, not posted.
- wrangler: `bash /home/nathi/minnal/cf_login.sh` (the project's `.env` token blocks a normal login).

## City table (27 Oct - 30 Nov 2026; days with a notice printed before its day: papers + state lists, double days once)

| City | Days | District people (2011) | Friend's page | Our page |
|---|---|---|---|---|
| Coimbatore | 18 | - | yes | Kovai Minnal, live |
| Chennai | 15 | - | no | Chennai Minnal, live |
| Dindigul | 14 | 21.6 lakh | no | - |
| Tiruppur | 13 | 24.8 lakh | yes | - |
| Trichy | 12 | 27.2 lakh | yes | - |
| Thanjavur | 11 | 24.1 lakh | no | - |
| Virudhunagar | 11 | 19.4 lakh | no | - |
| Pudukkottai | 11 | - | no | - |
| Madurai | 10 | 30.4 lakh | no | **30 Nov: Facebook page 1497938096737563 (profile 61597061041484) in Minnal Media, given to powercut-bot, the common token sees it**; **Instagram madurai_minnal (17841434599398334) linked, powercut-bot token sees it (30 Nov 20:00)**; Name = owner, phone (an older account maduraiminnal was suspended 13 Nov after Claude edited it in Chrome) |
| Ramanathapuram | 9 | 13.5 lakh | no | - |
| Viluppuram | 9 | - | no | - |
| Salem | 8 | 34.8 lakh | yes | Salem Minnal, live (power cuts) |
| Cuddalore | 8 | 26.1 lakh | no | - |
| Vellore | 8 | - | no | - |
| Tiruvallur | 4 | - | no | Facebook page only (in Minnal Media) |
| Thoothukudi | 4 | 17.5 lakh | no | - |

Status of the common power-cut set (30 Nov): bot renamed powercut-bot (was salem-bot; same token, checked). The app is still shown as "Salem Pages":
Meta refused to save a new name ("Privacy policy URL should represent a valid URL", although the page opens) - only a name, nothing depends on it.
Runner on Cloudflare: NOT built yet - Salem's jobs still run on GitHub; a new power-cut city goes live only when the runner exists.

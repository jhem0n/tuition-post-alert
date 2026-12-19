# Tuition Post Alert

A small free bot that watches Facebook tuition pages for me and sends the posts I actually care about straight to my Telegram.

No more scrolling through Facebook every few minutes. No more seeing a good tuition post three hours after someone else already got it.

---

## The problem

If you are a student looking for tuition jobs, you know how this goes.

Tuition media pages on Facebook post new requirements all day. Some of them look like this: *"Class 11, Physics + Math, 3 days a week, salary 5k, location..."*. The good ones get filled fast, often within the first hour. Whoever messages first usually gets the tuition.

The trouble is:

- There are many pages, and each one posts a lot.
- Most posts are not relevant to me (wrong class, wrong subject, wrong gender requirement).
- Facebook's feed is noisy and the algorithm does not show me posts in time.
- Turning on notifications for every post from every page means my phone buzzes all day, and I still have to open each post to find out whether it is something I can teach.
- Checking manually again and again wastes time and I still miss posts.

I did not need *more* notifications. I needed *the right* notifications.

## The solution

This project checks the pages for me every 10 minutes, filters the posts, and sends only the matching ones to a private Telegram chat. The full post text comes with it (class, subject, salary, location, contact), plus a link to the original post. So I can read it on the lock screen and decide immediately.

Right now it is set up for **HSC (Class 11 and 12) Physics and Math** tuition posts. Anything else is quietly ignored.

It runs completely free on GitHub Actions. No server, no paid hosting, nothing running on my laptop.

## How it works

```
Facebook page  ->  RSS feed (rss.app)  ->  GitHub Actions (every 10 min)
                                                   |
                                          check.py reads the feed
                                                   |
                                  new post?  ->  matches my filter?
                                                   |
                                         Telegram bot message
```

1. **rss.app** turns each Facebook page into an RSS feed.
2. **GitHub Actions** wakes up every 10 minutes and runs `check.py`.
3. The script reads every feed, cleans up the post text, and checks whether I have already seen it.
4. If it is new and it looks like an HSC Physics or Math tuition, it is sent to my Telegram bot.
5. The post is remembered in `seen.json` so I never get the same one twice.

## Features

- **Smart filter.** Only HSC (Class 11/12, XI/XII, "HSC 27" and so on) **and** Physics/Math (including Higher Math, and Bangla keywords) posts come through.
- **No duplicates.** Tracks posts by ID and also by content, so the same post uploaded twice by a page does not ping me twice.
- **No spam on first run.** The first run only records existing posts and sends nothing.
- **No old posts.** Anything older than 24 hours is skipped, even if it looks new to the bot.
- **Retries on failure.** If Telegram fails to send a message, the post is not marked as seen, so it gets tried again on the next run.
- **Multiple pages.** Add as many feeds as you like.
- **Secrets stay secret.** Bot token, chat ID and feed links live in GitHub Secrets, not in the code.
- **Test button.** A manual "test" run sends a hello message so I can check that Telegram is connected.

## Who is this for

- Students and university tutors looking for tuition jobs who do not want to miss early posts.
- Anyone who follows several Facebook pages for job posts, rentals, or announcements and wants a filtered alert instead of a noisy feed. Change the keywords and it works for other things too.
- Anyone who wants a simple example of a free "RSS to Telegram" bot with GitHub Actions.

### Example

A page posts this:

> Male tutor needed. Class: 11. Sub: Physics, Higher Math. Days: 4. Salary: 5k. Location: ...

Within about 10 to 30 minutes my phone shows a Telegram message with the whole post and the link. If the same page posts *"Class 11, Chemistry, Biology"*, I get nothing, because that is not what I teach.

## Tech stack

- **Python 3** with `feedparser` and `requests`
- **GitHub Actions** as the free scheduler
- **Telegram Bot API** for notifications
- **rss.app** to convert Facebook pages into RSS feeds

## Project structure

```
.
├── check.py                  # reads feeds, filters, sends to Telegram
├── seen.json                 # remembered posts (created automatically)
└── .github/workflows/
    └── run.yml               # runs check.py every 10 minutes
```

## Setup

1. **Create a Telegram bot** with [@BotFather](https://t.me/BotFather) and copy the token. Open the bot and press **Start**, then send any message.
2. **Get your chat ID** by opening `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` and finding `"chat":{"id": ...}`.
3. **Create an RSS feed** for each Facebook page on [rss.app](https://rss.app) and copy the feed links.
4. **Fork or copy this repo** (keep it public so GitHub Actions stays free and unlimited).
5. Go to **Settings > Secrets and variables > Actions** and add:

   | Secret | Value |
   |---|---|
   | `TG_TOKEN` | Your bot token |
   | `TG_CHAT_ID` | Your chat ID |
   | `FEEDS` | Your RSS feed links, one per line |

6. Open the **Actions** tab, run the workflow once with **test** ticked, and check that Telegram says the bot is working.
7. Run it once more with **test** unticked. This records the existing posts. From now on it runs on its own every 10 minutes.

## Customising the filter

The filter lives at the top of `check.py`:

```python
HSC = re.compile(r"hsc|class\W*(11|12)\b|\bxii?\b|এইচএসসি|একাদশ|দ্বাদশ", re.I)
SUBJECT = re.compile(r"physics|\bphy\b|math|পদার্থ|গণিত|ম্যাথ|ফিজিক্স", re.I)
```

Change these two lines to match whatever you are looking for (a different class, a different subject, a location, and so on). A post is sent only when **both** patterns match.

## Limitations (being honest)

- **Not instant.** GitHub Actions schedules can run a few minutes late, and rss.app's free plan refreshes feeds on its own schedule. Expect alerts to arrive some minutes after the post, not seconds.
- **Depends on rss.app.** If rss.app changes its free plan or stops supporting a page, that feed stops updating.
- **Only public page posts.** It cannot see private groups or anything behind a login.
- **Filter is keyword based.** If someone writes "Inter" instead of "HSC" or "Class 11", the post can be missed. I tune the patterns when that happens.
- **Scheduled runs can pause.** GitHub may disable scheduled workflows in repos with no activity for a long time. If that happens, just re-enable the workflow in the Actions tab.

## Ideas for later

- Filter by location or gender requirement
- Add more subjects (Chemistry, ICT, English)
- Reply buttons in Telegram, for example "Open post" and "WhatsApp"
- A daily summary message
- Support for other sources besides Facebook

## Disclaimer

This is a personal project for learning and for my own use. It is not affiliated with or endorsed by Facebook, Meta, rss.app, or Telegram. It only reads publicly available posts through an RSS service and does not log in to any Facebook account. Please respect the rules of the pages and services you use.

## Author

Built by me, one evening, after missing one tuition post too many.

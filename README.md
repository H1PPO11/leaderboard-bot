# playmon3y leaderboard -> Discord, every hour

Every hour, GitHub takes a screenshot of https://playmon3y.battleblox.vip/ and posts it
in your Discord channel. It's free, and you don't need to keep your computer on.

## Setup (about 10 minutes)

### 1. Make a Discord webhook
1. In Discord, right-click the channel and choose **Edit Channel**.
2. Go to **Integrations**, then **Webhooks**, then **New Webhook**.
3. Name it something like "Leaderboard" and click **Copy Webhook URL**.
4. Keep that URL private. Anyone who has it can post in your channel.

### 2. Put these files on GitHub
1. Go to https://github.com/new and create a repo, for example `leaderboard-bot`.
   - **Public** repos get unlimited free Actions minutes.
   - **Private** works too. An hourly run uses roughly 1,000-1,500 of your 2,000 free minutes a month.
2. On the new repo page, click **uploading an existing file**.
3. Drag in `bot.py`, `requirements.txt`, `README.md` and the **whole `.github` folder**.
   The file must end up at `.github/workflows/leaderboard.yml`.
4. Click **Commit changes**.

> Tip: on a Mac, Finder hides folders that start with a dot. Press **Cmd + Shift + .** to show them.

### 3. Add the webhook as a secret
1. In the repo, open **Settings**, then **Secrets and variables**, then **Actions**.
2. Click **New repository secret**.
3. For the name, type `DISCORD_WEBHOOK_URL`. For the value, paste your webhook URL. Click **Add secret**.

### 4. Test it
1. Open the **Actions** tab. If it asks, click the button to enable workflows.
2. Click **Post leaderboard to Discord**, then **Run workflow**, then **Run workflow** again.
3. After about a minute, the screenshot should show up in your channel.

After that it runs every hour by itself.

## Good to know
- If the screenshot fails (for example, the site shows a "verify you are human" page),
  the bot posts the leaderboard as a text table instead. The Actions log says which one it posted.
- To change how often it runs, edit the `cron` line in `.github/workflows/leaderboard.yml`.
  For example, `0 */2 * * *` runs every 2 hours.
- GitHub pauses scheduled runs if a **public** repo has no commits for 60 days.
  If that happens, click "Enable workflow" in the Actions tab.
- To stop it, go to the **Actions** tab, pick **Post leaderboard to Discord**, click **...**, and choose **Disable workflow**.

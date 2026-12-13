# Hydra Intel autoposter: setup

This folder posts to Instagram by itself. GitHub checks twice an hour. When an item in `schedule.json` is due, it publishes it and writes it down in `posted.json`.

Never paste a token or password into a chat, a file in this folder, or a commit. Tokens go only into GitHub **Secrets**.

## One-time setup (about 30 minutes)

### 1. Instagram account type
In the Instagram app: Settings > Account type and tools > switch to a **Business** (or Creator) account. Skip this if it already is one.

### 2. Put this folder on GitHub
Create a new **public** repository (for example `hydra-intel-autopost`) and push this folder to it.
It must be public: Instagram downloads each picture and video from a public link.
This means anyone who finds the repo can see posts a few days early.

### 3. Create the Meta app and the token
1. Go to developers.facebook.com, log in, and choose **My Apps > Create app**.
2. Add the **Instagram** product and choose **API setup with Instagram login**.
3. Under "Generate access tokens", add the Hydra Intel Instagram account and log in to it.
4. Allow these permissions: `instagram_business_basic`, `instagram_business_content_publish`, and `instagram_business_manage_comments` (the last one is only for the first comment).
5. Click **Generate token** and copy it.

The app can stay in Development mode. It only posts to your own account.
Meta changes these screens often. If a name is different, look for the closest match.

### 4. Give the token to GitHub
In the repo: Settings > Secrets and variables > Actions > **New repository secret**.
Name: `IG_TOKEN`. Value: the token from step 3.

### 5. Let the token renew itself
The token lasts 60 days. A second job extends it twice a month, but it needs permission to save the new one.
1. GitHub > your profile picture > Settings > Developer settings > Fine-grained tokens > Generate new token.
2. Repository access: only this repo. Permission: **Secrets: Read and write**. Choose the longest expiry offered.
3. Save it as a second repository secret named `SECRETS_PAT`.

If you skip this step, make a new Instagram token (step 3) every 50 days and replace `IG_TOKEN`.

### 6. Test before trusting it
In the repo: Actions > **Publish to Instagram** > Run workflow > tick **Test only, post nothing** > Run.
Open the run and read the log. It should list what is waiting and show no errors.
The first real post is the true test. Check Instagram after it goes out.

## How it behaves
- **Late items are not posted.** If an item is more than 6 hours late (for example, setup was not finished), it is marked skipped. Post it by hand from the phone bundle.
- **No double posts.** Each item is recorded in `posted.json`, and the script also checks the account for the same caption.
- **If a post fails**, GitHub emails the repo owner and the script tries again 30 minutes later.
- **GitHub can run a few minutes late.** A 09:00 post may go out at 09:10.
- **AI label** is turned on for every item (`"ai_label": true` in `schedule.json`). Change it to `false` for an item that has no AI-made picture or sound.
- **Pinning the first comment is manual.** The script adds the comment; pin it in the app.

## Adding more posts later
1. Ask Claude for the next batch. It rebuilds the phone bundle with the new dates.
2. On the PC, in this folder, run:
   `python build_from_bundle.py "D:/Github Deployed LEO's Projects/Hydra Intel Social/07 Phone bundle" 2026`
   (use the year of the posts). This rebuilds `media/` and `schedule.json`.
3. Commit and push. Items already in `posted.json` are never posted again, so give new items new numbers or dates.

## Stop everything
Repo > Actions > Publish to Instagram > the "..." menu > **Disable workflow**.

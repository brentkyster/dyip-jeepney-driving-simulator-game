# Put the game online, then turn on accounts

Everything here is free and needs no payment card. Do part 1 first, because part 2 needs your game's address.

## Part 1: put the game online (GitHub Pages)

1. Open the repository on GitHub and go to **Settings**, then **Pages** in the left menu.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
3. Choose the branch **main** and the folder **/ (root)**, then press **Save**.
4. Wait a few minutes (the first time can take longer) and refresh. The address appears at the top:
   https://brentkyster.github.io/dyip-jeepney-driving-simulator-game/

Every later change on `main` goes online by itself.

## Part 2: accounts and online saves (Supabase)

1. Go to https://supabase.com, sign up and create a **New project** on the Free plan.
   Keep the database password somewhere safe; the game does not need it. Choose the Singapore region.
2. Open **SQL Editor**, paste everything in `supabase.sql` and press **Run**. Run it only once.
3. Open **Authentication > Sign In / Providers > Email** and turn off **Confirm email**, then save.
   This matters: the built-in email sender only writes to members of your own Supabase team,
   so other players would never receive a confirmation email.
4. Open **Authentication > URL Configuration**. Set **Site URL** to your game's address from part 1,
   and add the same address under **Redirect URLs**.
5. Press **Connect** at the top and copy the **Project URL** (`https://something.supabase.co`).
   Then open **Settings > API Keys** and copy the **Publishable key** (`sb_publishable_...`).
6. On GitHub, open `js/config.js`, press the pencil, put both values between the quotes and commit to `main`:

       export const SUPABASE_URL = 'https://something.supabase.co';
       export const SUPABASE_ANON_KEY = 'sb_publishable_...';

7. Wait a few minutes, open the game's address, choose **Log in to save online** and make an account.
   Check **Table Editor > saves** in Supabase: one row should appear.

**Never paste the secret key (`sb_secret_...`) or `service_role` key into the game.** Anyone could read it and change every save.
The publishable key is safe in public, because the rules in `supabase.sql` let each player reach only their own save.

## Good to know

- Free projects pause after about a week without use. Open the Supabase dashboard to wake one up. Saves are kept.
- "Forgot password" sends an email, so it reaches other players only after you connect your own email sender (custom SMTP) in Supabase.
- With **Confirm email** off, a player can sign up with a mistyped address, and could not reset that password later.
- The game always saves on the device first. If the internet drops, it keeps working and saves online later.

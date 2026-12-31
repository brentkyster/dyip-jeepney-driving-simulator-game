# Turn on accounts and online saves

This uses Supabase's free plan. It takes about 10 minutes and no code.

1. Go to https://supabase.com, sign up and create a new project. Choose the Singapore region, the closest to the Philippines.
2. Open **SQL Editor**, paste everything in `supabase.sql` and press **Run**. This creates one private save per player.
3. Open **Project Settings > API**. Copy the **Project URL** and the **anon** (or **publishable**) key.
4. Paste both into `js/config.js`:

       export const SUPABASE_URL = 'https://yourproject.supabase.co';
       export const SUPABASE_ANON_KEY = 'your anon key';

5. Upload the game folder to your host (see `README.md`).
6. In Supabase, open **Authentication > URL Configuration** and set **Site URL** to your game's address.
   Email links for confirming and resetting passwords go there.

**Never paste the `service_role` or secret key into the game.** Anyone could read and change every player's save.
The anon key is safe to publish, because the rules in `supabase.sql` let each player reach only their own save.

## Good to know

- Free projects pause after about a week without use. Open the Supabase dashboard to wake one up.
- The built-in email sender allows only a few emails an hour. If many players sign up, either connect your own
  email sender (**Authentication > SMTP**) or turn off **Confirm email** under **Sign In / Providers > Email**.
- The game always saves on the device first. If the internet drops, it keeps working and saves online later.

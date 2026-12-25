/* Loot Fleet v2 public config. The anon/publishable key is meant to ship in the
   browser; row-level security in Supabase keeps each player's data private.
   Leave the Supabase strings empty to run fully local (guest-only).

   PRO: paste your Stripe Payment Link (a recurring monthly product) into proLink.
   proPortal is your Stripe customer-portal login link (Settings > Billing > Customer portal).
   Leave proLink empty and the Pro sheet shows "Checkout not configured". */
window.LOOTFLEET = {
  supabaseUrl:     'https://emldvvlaanyivpmxyylr.supabase.co',
  supabaseAnonKey: 'sb_publishable_IQWzW1tsUf-Rsg9Q55sJrA_RkdNIe6R',
  proLink:   'https://buy.stripe.com/5kQeV57660hY5tsbbU7N600',   // e.g. 'https://buy.stripe.com/xxxxxxxx'
  proPortal: 'https://billing.stripe.com/p/login/5kQeV57660hY5tsbbU7N600',   // e.g. 'https://billing.stripe.com/p/login/xxxxxxxx'
  proPrice:  '$19.99',
  siteUrl:   'https://lootfleet.com',   // used for bring-a-friend invite links
  privacy:   '/privacy.html',
  terms:     '/terms.html',
  // Black Market checkout (bm-shop-v2). false = the page is a shop window: ships and prices, price buttons say Soon.
  // The Stripe key needs Checkout Sessions: Write, Payment Intents: Read, Charges and Refunds: Read (set Dec 25, 2026).
  bmOpen:    true,
  // App push notifications. Turn on once the platform is set up (iOS: APNs key + Push capability; Android: Firebase google-services.json).
  pushIOS:     false,
  pushAndroid: false
};

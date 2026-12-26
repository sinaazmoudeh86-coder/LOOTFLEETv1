package com.lootfleet.game;

import android.content.Intent;
import android.net.Uri;
import com.android.billingclient.api.AcknowledgePurchaseParams;
import com.android.billingclient.api.BillingClient;
import com.android.billingclient.api.BillingClientStateListener;
import com.android.billingclient.api.BillingFlowParams;
import com.android.billingclient.api.BillingResult;
import com.android.billingclient.api.PendingPurchasesParams;
import com.android.billingclient.api.ProductDetails;
import com.android.billingclient.api.Purchase;
import com.android.billingclient.api.PurchasesUpdatedListener;
import com.android.billingclient.api.QueryProductDetailsParams;
import com.android.billingclient.api.QueryPurchasesParams;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.Collections;
import java.util.List;

/**
 * Loot Fleet purchases on Google Play (Play Billing Library 8): the Pro subscription and the
 * Black Market ships (one-time products, never consumed). Same JS name and methods as the
 * iOS StoreKit bridge ("LFStore"), so the game code is shared. Purchases are confirmed on
 * the server (iap-google-v2) with the purchase token; the device only reports what Play says.
 *
 * product() and purchase() take {id, type}: type "inapp" for a one-time product, anything
 * else (or nothing) for a subscription.
 */
@CapacitorPlugin(name = "LFStore")
public class LFStorePlugin extends Plugin implements PurchasesUpdatedListener {
    private BillingClient client;
    private PluginCall pendingBuy;
    private boolean pendingInapp;
    // Play gives no expiry on the device; an active subscription counts as Pro for a day and
    // is re-checked on every launch (signed-in players get the exact date from the server).
    private static final long LOCAL_GRACE_MS = 24L * 3600 * 1000;

    @Override
    public void load() {
        client = BillingClient.newBuilder(getContext())
            .setListener(this)
            .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
            .enableAutoServiceReconnection()
            .build();
    }

    private interface Ready { void run(); }
    private interface Got { void accept(ProductDetails d); }

    private static boolean isInapp(PluginCall call) { return "inapp".equals(call.getString("type", "")); }

    private void withClient(PluginCall call, Ready r) {
        if (client.isReady()) { r.run(); return; }
        client.startConnection(new BillingClientStateListener() {
            @Override public void onBillingSetupFinished(BillingResult res) {
                if (res.getResponseCode() == BillingClient.BillingResponseCode.OK) r.run();
                else call.reject("billing_unavailable: " + res.getDebugMessage());
            }
            @Override public void onBillingServiceDisconnected() { }
        });
    }

    private void details(String id, boolean inapp, PluginCall call, Got done) {
        QueryProductDetailsParams p = QueryProductDetailsParams.newBuilder()
            .setProductList(Collections.singletonList(QueryProductDetailsParams.Product.newBuilder()
                .setProductId(id).setProductType(inapp ? BillingClient.ProductType.INAPP : BillingClient.ProductType.SUBS).build()))
            .build();
        client.queryProductDetailsAsync(p, (res, result) -> {
            List<ProductDetails> list = result == null ? null : result.getProductDetailsList();
            if (res.getResponseCode() != BillingClient.BillingResponseCode.OK || list == null || list.isEmpty()) {
                call.reject("not_found"); return;
            }
            done.accept(list.get(0));
        });
    }

    private static String priceOf(ProductDetails d) {
        try {
            ProductDetails.OneTimePurchaseOfferDetails one = d.getOneTimePurchaseOfferDetails();
            if (one != null) return one.getFormattedPrice();
            return d.getSubscriptionOfferDetails().get(0).getPricingPhases().getPricingPhaseList()
                .get(d.getSubscriptionOfferDetails().get(0).getPricingPhases().getPricingPhaseList().size() - 1)
                .getFormattedPrice();
        } catch (Exception e) { return ""; }
    }

    @PluginMethod
    public void product(PluginCall call) {
        String id = call.getString("id", "");
        boolean inapp = isInapp(call);
        withClient(call, () -> details(id, inapp, call, d -> {
            JSObject o = new JSObject();
            o.put("id", d.getProductId()); o.put("price", priceOf(d)); o.put("title", d.getName());
            call.resolve(o);
        }));
    }

    @PluginMethod
    public void purchase(PluginCall call) {
        String id = call.getString("id", "");
        String account = call.getString("account", "");
        boolean inapp = isInapp(call);
        if (pendingBuy != null) { call.reject("busy"); return; }
        withClient(call, () -> details(id, inapp, call, d -> {
            BillingFlowParams.ProductDetailsParams.Builder item = BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(d);
            if (inapp) {
                // a one-time product with a single way to buy it needs no offer token
                if (d.getOneTimePurchaseOfferDetails() == null) { call.reject("no_offer"); return; }
            } else {
                if (d.getSubscriptionOfferDetails() == null || d.getSubscriptionOfferDetails().isEmpty()) { call.reject("no_offer"); return; }
                item.setOfferToken(d.getSubscriptionOfferDetails().get(0).getOfferToken());
            }
            BillingFlowParams.Builder b = BillingFlowParams.newBuilder().setProductDetailsParamsList(Collections.singletonList(item.build()));
            if (account != null && !account.isEmpty()) b.setObfuscatedAccountId(account);
            getActivity().runOnUiThread(() -> {
                pendingBuy = call;
                pendingInapp = inapp;
                call.setKeepAlive(true);
                BillingResult r = client.launchBillingFlow(getActivity(), b.build());
                if (r.getResponseCode() != BillingClient.BillingResponseCode.OK) {
                    pendingBuy = null; call.setKeepAlive(false);
                    call.reject("launch_failed: " + r.getDebugMessage());
                }
            });
        }));
    }

    @Override
    public void onPurchasesUpdated(BillingResult res, List<Purchase> purchases) {
        PluginCall call = pendingBuy;
        boolean inapp = pendingInapp;
        pendingBuy = null;
        int code = res.getResponseCode();
        if (purchases != null) for (Purchase p : purchases) acknowledge(p);
        if (call == null) {
            // renewals, pending purchases that completed, etc.
            notifyListeners("transaction", new JSObject());
            return;
        }
        JSObject o = new JSObject();
        if (code == BillingClient.BillingResponseCode.OK && purchases != null && !purchases.isEmpty()) {
            Purchase p = purchases.get(0);
            if (p.getPurchaseState() == Purchase.PurchaseState.PURCHASED) {
                o.put("status", "success");
                // a ship has no end date; only a subscription counts toward Pro on the device
                o.put("expires", inapp ? 0 : System.currentTimeMillis() + LOCAL_GRACE_MS);
            } else o.put("status", "pending");
            JSArray toks = new JSArray();
            toks.put(token(p));
            o.put("tokens", toks);
        } else if (code == BillingClient.BillingResponseCode.USER_CANCELED) {
            o.put("status", "cancelled");
        } else if (code == BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED) {
            o.put("status", "owned");
        } else {
            call.setKeepAlive(false);
            call.reject("purchase_failed: " + res.getDebugMessage());
            return;
        }
        call.setKeepAlive(false);
        call.resolve(o);
    }

    private JSObject token(Purchase p) {
        JSObject t = new JSObject();
        t.put("productId", p.getProducts().isEmpty() ? "" : p.getProducts().get(0));
        t.put("token", p.getPurchaseToken());
        return t;
    }

    private void acknowledge(Purchase p) {
        if (p.getPurchaseState() != Purchase.PurchaseState.PURCHASED || p.isAcknowledged()) return;
        client.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(p.getPurchaseToken()).build(), r -> { });
    }

    // Adds what Play holds for one product type to the answer: every token for the server, and
    // the purchases that are paid for as "active" (a ship never expires: expires 0).
    private void collect(BillingResult res, List<Purchase> list, boolean inapp, JSArray toks, JSArray active) {
        if (res.getResponseCode() != BillingClient.BillingResponseCode.OK || list == null) return;
        for (Purchase p : list) {
            toks.put(token(p));
            if (p.getPurchaseState() == Purchase.PurchaseState.PURCHASED) {
                acknowledge(p);
                JSObject a = new JSObject();
                a.put("id", p.getProducts().isEmpty() ? "" : p.getProducts().get(0));
                a.put("expires", inapp ? 0 : System.currentTimeMillis() + LOCAL_GRACE_MS);
                active.put(a);
            }
        }
    }

    private void current(PluginCall call) {
        JSArray toks = new JSArray();
        JSArray active = new JSArray();
        client.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.SUBS).build(), (res, list) -> {
            collect(res, list, false, toks, active);
            client.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.INAPP).build(), (res2, list2) -> {
                collect(res2, list2, true, toks, active);
                JSObject o = new JSObject();
                o.put("tokens", toks);
                o.put("active", active);
                call.resolve(o);
            });
        });
    }

    @PluginMethod
    public void entitlements(PluginCall call) { withClient(call, () -> current(call)); }

    @PluginMethod
    public void restore(PluginCall call) { withClient(call, () -> current(call)); }

    @PluginMethod
    public void manage(PluginCall call) {
        String id = call.getString("id", "pro_monthly_v2");
        String pkg = getContext().getPackageName();
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/account/subscriptions?sku=" + id + "&package=" + pkg));
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        getContext().startActivity(i);
        call.resolve();
    }
}

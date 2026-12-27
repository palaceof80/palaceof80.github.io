// palaceof80.com review request form -> email to the owner inbox.
// Runs as the Cloudflare Worker "review-form" (https://review-form.palaceof80.workers.dev).
// Bindings (set when the Worker is deployed, not in this file):
//   EMAIL             send_email, destination tuodev@gmail.com (where owner@palaceof80.com forwards)
//   TURNSTILE_SECRET  secret for the form's Turnstile check
// The site's form (review.html) posts JSON here. Each request is checked
// (Turnstile, a hidden honeypot field, required fields, lengths), then sent as
// a plain-text email from review-form@palaceof80.com with Reply-To set to the
// player's email, so replying goes straight to them.
import { EmailMessage } from "cloudflare:email";

const ALLOWED_ORIGINS = ["https://palaceof80.com", "https://www.palaceof80.com", "https://palaceof80.github.io"];
const TO = "tuodev@gmail.com";
const FROM = "review-form@palaceof80.com";
const ACTIONS = {
  frozen: "Account frozen", items: "Dust or palace sections removed", earnings: "Earnings removed or held",
  closed: "Account closed or suspended", deleted: "Account deleted", payout: "Payout amount looks wrong", other: "Something else",
};
const LIMITS = { name: 100, contact_email: 200, account: 200, action: 20, when: 100, details: 5000 };

function cors(origin) {
  const ok = ALLOWED_ORIGINS.includes(origin);
  return {
    "Access-Control-Allow-Origin": ok ? origin : ALLOWED_ORIGINS[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Vary": "Origin",
  };
}

function reply(status, body, origin) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", ...cors(origin) } });
}

const oneLine = (s) => String(s ?? "").replace(/[\r\n]+/g, " ").trim();
const emailOk = (s) => /^[^\s@<>"]+@[^\s@<>"]+\.[^\s@<>"]+$/.test(s);

// Encodes a header value (subject) so any characters survive.
function header(s) {
  return /^[\x20-\x7e]*$/.test(s) ? s : "=?UTF-8?B?" + btoa(String.fromCharCode(...new TextEncoder().encode(s))) + "?=";
}

function b64lines(text) {
  const bytes = new TextEncoder().encode(text);
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replace(/.{1,76}/g, "$&\r\n");
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(origin) });
    if (request.method !== "POST") return reply(405, { ok: false, error: "Use the form at palaceof80.com/review." }, origin);
    if (!ALLOWED_ORIGINS.includes(origin)) return reply(403, { ok: false, error: "Please use the form at palaceof80.com/review." }, origin);

    let f;
    try { f = await request.json(); } catch { return reply(400, { ok: false, error: "Something went wrong reading the form. Please try again." }, origin); }
    if (oneLine(f.website)) return reply(200, { ok: true }, origin);   // honeypot: bots fill it, people never see it

    for (const [k, n] of Object.entries(LIMITS)) {
      if (String(f[k] ?? "").length > n) return reply(400, { ok: false, error: `That's too long (${k}).` }, origin);
    }
    const name = oneLine(f.name), contact = oneLine(f.contact_email), account = oneLine(f.account);
    const action = ACTIONS[f.action] ? f.action : "other", when = oneLine(f.when);
    const details = String(f.details ?? "").trim();
    if (!emailOk(contact)) return reply(400, { ok: false, error: "Please enter an email address we can reply to." }, origin);
    if (!account) return reply(400, { ok: false, error: "Please enter the email address or player name on your account." }, origin);
    if (details.length < 10) return reply(400, { ok: false, error: "Please tell us a little about what happened." }, origin);
    if (f.agree !== true) return reply(400, { ok: false, error: "Please confirm the information is true." }, origin);

    // Turnstile: proves a person filled in the form.
    const check = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: String(f.turnstile ?? ""), remoteip: request.headers.get("CF-Connecting-IP") || "" }),
    }).then((r) => r.json()).catch(() => ({ success: false }));
    if (!check.success) return reply(400, { ok: false, error: "The robot check didn't go through. Please try again." }, origin);

    const ref = "R-" + Date.now().toString(36).toUpperCase().slice(-6) + Math.random().toString(36).slice(2, 5).toUpperCase();
    const received = new Date().toISOString().replace("T", " ").slice(0, 16) + " UTC";
    const body = [
      `Review request ${ref}`,
      `Received: ${received}`,
      "",
      `Name: ${name || "(not given)"}`,
      `Reply to: ${contact}`,
      `Account (email or player name): ${account}`,
      `What happened: ${ACTIONS[action]}`,
      `When: ${when || "(not given)"}`,
      "",
      "Their explanation:",
      details,
      "",
      "-- ",
      "Sent from the review request form at palaceof80.com/review (Terms, Section 12).",
      "Reply to this email to answer them; the reply goes to the address above.",
    ].join("\r\n");
    const subject = `Review request ${ref}: ${ACTIONS[action]} (${account})`.slice(0, 180);
    const raw = [
      `From: Palace of 80% review form <${FROM}>`,
      `To: <${TO}>`,
      `Reply-To: <${contact}>`,
      `Subject: ${header(subject)}`,
      `Date: ${new Date().toUTCString()}`,
      `Message-ID: <${ref}.${Date.now()}@palaceof80.com>`,
      "MIME-Version: 1.0",
      'Content-Type: text/plain; charset="utf-8"',
      "Content-Transfer-Encoding: base64",
      "",
      b64lines(body),
    ].join("\r\n");
    try {
      await env.EMAIL.send(new EmailMessage(FROM, TO, raw));
    } catch (e) {
      return reply(502, { ok: false, error: "We couldn't send your request just now. Please try again, or email owner@palaceof80.com." }, origin);
    }
    return reply(200, { ok: true, ref }, origin);
  },
};

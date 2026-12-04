#!/usr/bin/env bash
# Builds crumb-app/: an invented bakery pre-order app (React + Vite, Express, Postgres with Drizzle, Stripe,
# Resend, OpenAI) with a real git history. Six pull requests were merged, two are open, one was closed.
# The PR list that GitHub would return is in prs.json next to this script.
# Usage: make-crumb-app.sh [target folder]   (default: ./crumb-app)
set -eu
T="${1:-crumb-app}"
rm -rf "$T" && mkdir -p "$T" && cd "$T"
git init -q -b main
git config user.name "Crumb Dev"
git config user.email "dev@crumb.invalid"
git config commit.gpgsign false
at() { export GIT_AUTHOR_DATE="$1T10:00:00" GIT_COMMITTER_DATE="$1T10:00:00"; }
w() { mkdir -p "$(dirname "$1")"; cat > "$1"; }

# ---------------------------------------------------------------- the first version, straight on main
at 2026-10-01
w README.md <<'EOF'
# Crumb & Co.

Order cakes and bread from Crumb & Co. online and pick them up at the shop.

- `web/`: the shop (React + Vite)
- `server/`: the API (Express) and the database schema (Drizzle, Postgres)

Run `npm install`, set the variables listed in `.env.example`, then `npm run dev`.
EOF
w .env.example <<'EOF'
DATABASE_URL=
EOF
w package.json <<'EOF'
{
  "name": "crumb-app",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite & tsx watch server/index.ts",
    "build": "vite build",
    "test": "vitest run",
    "db:push": "drizzle-kit push"
  },
  "dependencies": {
    "drizzle-orm": "^0.36.0",
    "express": "^4.21.0",
    "pg": "^8.13.0",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.28.0",
    "zod": "^3.23.8"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.0",
    "drizzle-kit": "^0.28.0",
    "tsx": "^4.19.0",
    "typescript": "^5.6.0",
    "vite": "^5.4.0",
    "vitest": "^2.1.0"
  }
}
EOF
w vite.config.ts <<'EOF'
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://localhost:3001" } },
});
EOF
w drizzle.config.ts <<'EOF'
import { defineConfig } from "drizzle-kit";

export default defineConfig({
  schema: "./server/db/schema.ts",
  dialect: "postgresql",
  dbCredentials: { url: process.env.DATABASE_URL! },
});
EOF
w index.html <<'EOF'
<!doctype html>
<html lang="en">
  <head><meta charset="utf-8"><title>Crumb &amp; Co.</title></head>
  <body><div id="root"></div><script type="module" src="/web/src/main.tsx"></script></body>
</html>
EOF
w web/src/main.tsx <<'EOF'
import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Menu from "./pages/Menu";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <Routes>
      <Route path="/" element={<Menu />} />
    </Routes>
  </BrowserRouter>
);
EOF
w web/src/api.ts <<'EOF'
export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch("/api" + path, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) throw new Error(`API ${path} failed: ${res.status}`);
  return res.json() as Promise<T>;
}
EOF
w web/src/pages/Menu.tsx <<'EOF'
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

type Product = { id: number; name: string; priceCents: number; allergens: string[]; leadDays: number };

export default function Menu() {
  const [products, setProducts] = useState<Product[] | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    api<Product[]>("/menu").then(setProducts).catch(() => setError("The menu could not be loaded."));
  }, []);
  if (error) return <p role="alert">{error}</p>;
  if (!products) return <p>Loading the menu...</p>;
  return (
    <main>
      <h1>Today at Crumb &amp; Co.</h1>
      <ul className="menu">
        {products.map((p) => (
          <li key={p.id}>
            <Link to={`/cake/${p.id}`}>{p.name}</Link> ${(p.priceCents / 100).toFixed(2)}
            {p.allergens.map((a) => <span className="allergen" key={a}>{a}</span>)}
            <small>Order {p.leadDays} day(s) ahead</small>
          </li>
        ))}
      </ul>
    </main>
  );
}
EOF
w server/db/client.ts <<'EOF'
import { drizzle } from "drizzle-orm/node-postgres";
import pg from "pg";
import * as schema from "./schema";

const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
export const db = drizzle(pool, { schema });
EOF
w server/db/schema.ts <<'EOF'
import { pgTable, serial, text, integer, boolean } from "drizzle-orm/pg-core";

export const products = pgTable("products", {
  id: serial("id").primaryKey(),
  name: text("name").notNull(),
  priceCents: integer("price_cents").notNull(),
  allergens: text("allergens").array().notNull().default([]),
  leadDays: integer("lead_days").notNull().default(1),
  active: boolean("active").notNull().default(true),
});
EOF
w server/routes/menu.ts <<'EOF'
import { Router } from "express";
import { eq } from "drizzle-orm";
import { db } from "../db/client";
import { products } from "../db/schema";

export const menuRouter = Router();

menuRouter.get("/menu", async (_req, res) => {
  const rows = await db.select().from(products).where(eq(products.active, true));
  res.json(rows);
});
EOF
w server/index.ts <<'EOF'
import express from "express";
import { menuRouter } from "./routes/menu";

const app = express();
app.use(express.json());
app.use("/api", menuRouter);

app.listen(3001, () => console.log("Crumb API on :3001"));
EOF
git add -A && git commit -q -m "First version: menu page and menu API"

merge() { # merge a feature branch into main the way GitHub's merge button does
  at "$2"; git checkout -q main; git merge -q --no-ff "$1" -m "Merge pull request #$3 from crumb/$1"; git branch -q -D "$1"; }

# ---------------------------------------------------------------- PR 1: cake page
at 2026-10-06; git checkout -q -b feat/cake-page
w web/src/main.tsx <<'EOF'
import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Menu from "./pages/Menu";
import CakeDetail from "./pages/CakeDetail";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <Routes>
      <Route path="/" element={<Menu />} />
      <Route path="/cake/:id" element={<CakeDetail />} />
    </Routes>
  </BrowserRouter>
);
EOF
w web/src/pages/CakeDetail.tsx <<'EOF'
import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api";
import { addToCart } from "../cart";

type Product = { id: number; name: string; priceCents: number; allergens: string[]; leadDays: number };

export default function CakeDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [product, setProduct] = useState<Product | null>(null);
  const [message, setMessage] = useState("");
  useEffect(() => {
    api<Product[]>("/menu").then((all) => setProduct(all.find((p) => String(p.id) === id) ?? null));
  }, [id]);
  if (!product) return <p>Loading...</p>;
  return (
    <main>
      <h1>{product.name}</h1>
      <label>
        Message on the cake (40 characters at most)
        <input maxLength={40} value={message} onChange={(e) => setMessage(e.target.value)} />
      </label>
      <button onClick={() => { addToCart({ productId: product.id, message }); navigate("/"); }}>Add to order</button>
    </main>
  );
}
EOF
w web/src/cart.ts <<'EOF'
export type CartLine = { productId: number; message: string };
const KEY = "crumb-cart";

export function readCart(): CartLine[] {
  try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch { return []; }
}
export function addToCart(line: CartLine) {
  localStorage.setItem(KEY, JSON.stringify([...readCart(), line]));
}
export function clearCart() {
  localStorage.removeItem(KEY);
}
EOF
git add -A && git commit -q -m "Cake page with a message on the cake"
merge feat/cake-page 2026-10-08 1

# ---------------------------------------------------------------- PR 2: orders
at 2026-10-12; git checkout -q -b feat/orders
w server/db/schema.ts <<'EOF'
import { pgTable, serial, text, integer, boolean, timestamp } from "drizzle-orm/pg-core";

export const products = pgTable("products", {
  id: serial("id").primaryKey(),
  name: text("name").notNull(),
  priceCents: integer("price_cents").notNull(),
  allergens: text("allergens").array().notNull().default([]),
  leadDays: integer("lead_days").notNull().default(1),
  active: boolean("active").notNull().default(true),
});

export const orders = pgTable("orders", {
  id: serial("id").primaryKey(),
  email: text("email").notNull(),
  name: text("name").notNull(),
  status: text("status").notNull().default("pending"), // pending -> paid -> ready -> picked_up
  totalCents: integer("total_cents").notNull(),
  createdAt: timestamp("created_at").notNull().defaultNow(),
  paidAt: timestamp("paid_at"),
});

export const orderItems = pgTable("order_items", {
  id: serial("id").primaryKey(),
  orderId: integer("order_id").notNull().references(() => orders.id),
  productId: integer("product_id").notNull().references(() => products.id),
  message: text("message").notNull().default(""),
  priceCents: integer("price_cents").notNull(),
});
EOF
w server/routes/orders.ts <<'EOF'
import { Router } from "express";
import { z } from "zod";
import { eq, inArray } from "drizzle-orm";
import { db } from "../db/client";
import { orders, orderItems, products } from "../db/schema";

export const ordersRouter = Router();

const NewOrder = z.object({
  name: z.string().min(1),
  email: z.string().email(),
  lines: z.array(z.object({ productId: z.number(), message: z.string().max(40) })).min(1),
});

ordersRouter.post("/orders", async (req, res) => {
  const parsed = NewOrder.safeParse(req.body);
  if (!parsed.success) return res.status(400).json({ error: "Invalid order" });
  const { name, email, lines } = parsed.data;
  const found = await db.select().from(products).where(inArray(products.id, lines.map((l) => l.productId)));
  const price = new Map(found.map((p) => [p.id, p.priceCents]));
  const totalCents = lines.reduce((sum, l) => sum + (price.get(l.productId) ?? 0), 0);
  const [order] = await db.insert(orders).values({ name, email, totalCents }).returning();
  await db.insert(orderItems).values(lines.map((l) => ({ orderId: order.id, productId: l.productId, message: l.message, priceCents: price.get(l.productId) ?? 0 })));
  res.status(201).json({ id: order.id, totalCents });
});

ordersRouter.get("/orders/:id", async (req, res) => {
  const [order] = await db.select().from(orders).where(eq(orders.id, Number(req.params.id)));
  if (!order) return res.status(404).json({ error: "Not found" });
  res.json({ id: order.id, status: order.status, totalCents: order.totalCents });
});
EOF
w server/index.ts <<'EOF'
import express from "express";
import { menuRouter } from "./routes/menu";
import { ordersRouter } from "./routes/orders";

const app = express();
app.use(express.json());
app.use("/api", menuRouter);
app.use("/api", ordersRouter);

app.listen(3001, () => console.log("Crumb API on :3001"));
EOF
w web/src/main.tsx <<'EOF'
import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Menu from "./pages/Menu";
import CakeDetail from "./pages/CakeDetail";
import Checkout from "./pages/Checkout";
import OrderStatus from "./pages/OrderStatus";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <Routes>
      <Route path="/" element={<Menu />} />
      <Route path="/cake/:id" element={<CakeDetail />} />
      <Route path="/checkout" element={<Checkout />} />
      <Route path="/order/:id" element={<OrderStatus />} />
    </Routes>
  </BrowserRouter>
);
EOF
w web/src/pages/Checkout.tsx <<'EOF'
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { readCart, clearCart } from "../cart";

export default function Checkout() {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const lines = readCart();
  async function placeOrder() {
    const order = await api<{ id: number }>("/orders", { method: "POST", body: JSON.stringify({ name, email, lines }) });
    clearCart();
    navigate(`/order/${order.id}`);
  }
  if (!lines.length) return <p>Your order is empty.</p>;
  return (
    <main>
      <h1>Your order</h1>
      <input placeholder="Your name" value={name} onChange={(e) => setName(e.target.value)} />
      <input placeholder="E-mail" value={email} onChange={(e) => setEmail(e.target.value)} />
      <button onClick={placeOrder}>Place order</button>
    </main>
  );
}
EOF
w web/src/pages/OrderStatus.tsx <<'EOF'
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api";

type Order = { id: number; status: string; totalCents: number };
const LABEL: Record<string, string> = { pending: "Waiting for payment", paid: "Paid: we are baking it", ready: "Ready for pickup", picked_up: "Picked up" };

export default function OrderStatus() {
  const { id } = useParams();
  const [order, setOrder] = useState<Order | null>(null);
  useEffect(() => { api<Order>(`/orders/${id}`).then(setOrder); }, [id]);
  if (!order) return <p>Loading your order...</p>;
  return (
    <main>
      <h1>Order #{order.id}</h1>
      <p>{LABEL[order.status] ?? order.status}</p>
    </main>
  );
}
EOF
git add -A && git commit -q -m "Orders: tables, API, checkout form and status page"
merge feat/orders 2026-10-15 2

# ---------------------------------------------------------------- PR 3: Stripe checkout
at 2026-10-19; git checkout -q -b feat/stripe-checkout
python3 - <<'PY'
import json
p = json.load(open("package.json"))
p["dependencies"]["stripe"] = "^17.3.0"
p["dependencies"] = dict(sorted(p["dependencies"].items()))
open("package.json", "w").write(json.dumps(p, indent=2) + "\n")
PY
printf 'DATABASE_URL=\nSTRIPE_SECRET_KEY=\nPUBLIC_URL=\n' > .env.example
w server/routes/checkout.ts <<'EOF'
import { Router } from "express";
import Stripe from "stripe";
import { eq } from "drizzle-orm";
import { db } from "../db/client";
import { orders } from "../db/schema";

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);
export const checkoutRouter = Router();

checkoutRouter.post("/checkout", async (req, res) => {
  const [order] = await db.select().from(orders).where(eq(orders.id, Number(req.body.orderId)));
  if (!order || order.status !== "pending") return res.status(400).json({ error: "Order cannot be paid" });
  const session = await stripe.checkout.sessions.create({
    mode: "payment",
    customer_email: order.email,
    line_items: [{ price_data: { currency: "usd", unit_amount: order.totalCents, product_data: { name: `Crumb order #${order.id}` } }, quantity: 1 }],
    metadata: { orderId: String(order.id) },
    success_url: `${process.env.PUBLIC_URL}/order/${order.id}`,
    cancel_url: `${process.env.PUBLIC_URL}/checkout`,
  });
  res.json({ url: session.url });
});
EOF
w server/index.ts <<'EOF'
import express from "express";
import { menuRouter } from "./routes/menu";
import { ordersRouter } from "./routes/orders";
import { checkoutRouter } from "./routes/checkout";

const app = express();
app.use(express.json());
app.use("/api", menuRouter);
app.use("/api", ordersRouter);
app.use("/api", checkoutRouter);

app.listen(3001, () => console.log("Crumb API on :3001"));
EOF
w web/src/pages/Checkout.tsx <<'EOF'
import { useState } from "react";
import { api } from "../api";
import { readCart, clearCart } from "../cart";

export default function Checkout() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [busy, setBusy] = useState(false);
  const lines = readCart();
  async function payNow() {
    setBusy(true);
    const order = await api<{ id: number }>("/orders", { method: "POST", body: JSON.stringify({ name, email, lines }) });
    const { url } = await api<{ url: string }>("/checkout", { method: "POST", body: JSON.stringify({ orderId: order.id }) });
    clearCart();
    window.location.href = url; // Stripe's hosted payment page
  }
  if (!lines.length) return <p>Your order is empty.</p>;
  return (
    <main>
      <h1>Your order</h1>
      <input placeholder="Your name" value={name} onChange={(e) => setName(e.target.value)} />
      <input placeholder="E-mail" value={email} onChange={(e) => setEmail(e.target.value)} />
      <button disabled={busy} onClick={payNow}>Pay now</button>
    </main>
  );
}
EOF
git add -A && git commit -q -m "Pay with Stripe Checkout"
merge feat/stripe-checkout 2026-10-22 3

# ---------------------------------------------------------------- PR 4: payment webhook
at 2026-10-26; git checkout -q -b feat/payment-webhook
printf 'DATABASE_URL=\nSTRIPE_SECRET_KEY=\nSTRIPE_WEBHOOK_SECRET=\nPUBLIC_URL=\n' > .env.example
python3 - <<'PY'
s = open("server/db/schema.ts").read()
s += '''
export const paymentEvents = pgTable("payment_events", {
  id: text("id").primaryKey(), // Stripe event id: a repeated event is ignored
  orderId: integer("order_id").notNull().references(() => orders.id),
  receivedAt: timestamp("received_at").notNull().defaultNow(),
});
'''
open("server/db/schema.ts", "w").write(s)
PY
w server/routes/webhook.ts <<'EOF'
import express, { Router } from "express";
import Stripe from "stripe";
import { eq } from "drizzle-orm";
import { db } from "../db/client";
import { orders, paymentEvents } from "../db/schema";

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);
export const webhookRouter = Router();

webhookRouter.post("/stripe/webhook", express.raw({ type: "application/json" }), async (req, res) => {
  let event: Stripe.Event;
  try {
    event = stripe.webhooks.constructEvent(req.body, req.headers["stripe-signature"] as string, process.env.STRIPE_WEBHOOK_SECRET!);
  } catch {
    return res.status(400).send("Bad signature");
  }
  if (event.type !== "checkout.session.completed") return res.json({ ignored: true });
  const session = event.data.object as Stripe.Checkout.Session;
  const orderId = Number(session.metadata?.orderId);
  const inserted = await db.insert(paymentEvents).values({ id: event.id, orderId }).onConflictDoNothing().returning();
  if (inserted.length === 0) return res.json({ duplicate: true });
  await db.update(orders).set({ status: "paid", paidAt: new Date() }).where(eq(orders.id, orderId));
  res.json({ ok: true });
});
EOF
w server/index.ts <<'EOF'
import express from "express";
import { menuRouter } from "./routes/menu";
import { ordersRouter } from "./routes/orders";
import { checkoutRouter } from "./routes/checkout";
import { webhookRouter } from "./routes/webhook";

const app = express();
app.use("/api", webhookRouter); // before express.json(): Stripe signs the raw body
app.use(express.json());
app.use("/api", menuRouter);
app.use("/api", ordersRouter);
app.use("/api", checkoutRouter);

app.listen(3001, () => console.log("Crumb API on :3001"));
EOF
w tests/webhook.test.ts <<'EOF'
import { describe, it, expect } from "vitest";

// The webhook stores the Stripe event id before it marks the order as paid.
// A second delivery of the same event inserts nothing, so the order is marked once.
describe("payment webhook", () => {
  it("treats a repeated event id as a duplicate", () => {
    const seen = new Set<string>();
    const handle = (id: string) => (seen.has(id) ? "duplicate" : (seen.add(id), "paid"));
    expect(handle("evt_1")).toBe("paid");
    expect(handle("evt_1")).toBe("duplicate");
  });
});
EOF
git add -A && git commit -q -m "Stripe webhook marks the order paid, once per event"
merge feat/payment-webhook 2026-10-29 4

# ---------------------------------------------------------------- PR 9 (closed, never merged): Supabase auth trial
at 2026-11-03; git checkout -q -b try/supabase-auth
python3 - <<'PY'
import json
p = json.load(open("package.json"))
p["dependencies"]["@supabase/supabase-js"] = "^2.45.0"
open("package.json", "w").write(json.dumps(p, indent=2) + "\n")
PY
w web/src/auth.ts <<'EOF'
import { createClient } from "@supabase/supabase-js";
export const supabase = createClient(import.meta.env.VITE_SUPABASE_URL, import.meta.env.VITE_SUPABASE_ANON_KEY);
EOF
git add -A && git commit -q -m "Try Supabase sign-in for customers"
git checkout -q main && git branch -q -D try/supabase-auth

# ---------------------------------------------------------------- PR 5: confirmation e-mail
at 2026-11-03; git checkout -q -b feat/confirmation-email
python3 - <<'PY'
import json
p = json.load(open("package.json"))
p["dependencies"]["resend"] = "^4.0.0"
p["dependencies"] = dict(sorted(p["dependencies"].items()))
open("package.json", "w").write(json.dumps(p, indent=2) + "\n")
PY
printf 'DATABASE_URL=\nSTRIPE_SECRET_KEY=\nSTRIPE_WEBHOOK_SECRET=\nRESEND_API_KEY=\nBAKERY_INBOX=\nPUBLIC_URL=\n' > .env.example
w server/email.ts <<'EOF'
import { Resend } from "resend";

const resend = new Resend(process.env.RESEND_API_KEY);

// One e-mail to the customer, and a copy to the bakery inbox: the team reads its orders there.
export async function sendConfirmation(order: { id: number; email: string; name: string; totalCents: number }) {
  const total = (order.totalCents / 100).toFixed(2);
  await resend.emails.send({
    from: "Crumb & Co. <orders@crumb.invalid>",
    to: order.email,
    bcc: process.env.BAKERY_INBOX,
    subject: `We got your order #${order.id}`,
    text: `Hi ${order.name}, your order #${order.id} ($${total}) is paid. We will e-mail you when it is ready for pickup.`,
  });
}
EOF
python3 - <<'PY'
s = open("server/routes/webhook.ts").read()
s = s.replace('import { orders, paymentEvents } from "../db/schema";\n', 'import { orders, paymentEvents } from "../db/schema";\nimport { sendConfirmation } from "../email";\n')
s = s.replace('  await db.update(orders).set({ status: "paid", paidAt: new Date() }).where(eq(orders.id, orderId));\n',
              '  const [order] = await db.update(orders).set({ status: "paid", paidAt: new Date() }).where(eq(orders.id, orderId)).returning();\n  await sendConfirmation(order);\n')
open("server/routes/webhook.ts", "w").write(s)
PY
git add -A && git commit -q -m "E-mail the customer when the order is paid, copy to the bakery"
merge feat/confirmation-email 2026-11-05 5

# ---------------------------------------------------------------- PR 6: AI cake messages
at 2026-11-14; git checkout -q -b feat/ai-messages
python3 - <<'PY'
import json
p = json.load(open("package.json"))
p["dependencies"]["openai"] = "^4.70.0"
p["dependencies"] = dict(sorted(p["dependencies"].items()))
open("package.json", "w").write(json.dumps(p, indent=2) + "\n")
PY
printf 'DATABASE_URL=\nSTRIPE_SECRET_KEY=\nSTRIPE_WEBHOOK_SECRET=\nRESEND_API_KEY=\nBAKERY_INBOX=\nOPENAI_API_KEY=\nPUBLIC_URL=\n' > .env.example
w server/ai/suggest.ts <<'EOF'
import OpenAI from "openai";

const client = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

// Three short messages for the top of a cake, from what the customer tells us about the occasion.
export async function suggestMessages(occasion: string): Promise<string[]> {
  const res = await client.chat.completions.create({
    model: "gpt-4o-mini",
    max_tokens: 120,
    messages: [
      { role: "system", content: "You write messages for the top of a cake. Reply with three lines, each under 40 characters, no emojis." },
      { role: "user", content: occasion.slice(0, 200) },
    ],
  });
  return (res.choices[0]?.message?.content ?? "").split("\n").map((l) => l.trim()).filter(Boolean);
}
EOF
w server/ai/judge.ts <<'EOF'
// A code check, not a model: the piping bag fits 40 characters and some words never go on a cake.
const BANNED = ["damn", "hell", "stupid"];

export function fitsOnCake(message: string): boolean {
  if (message.length === 0 || message.length > 40) return false;
  if (/[\u{1F300}-\u{1FAFF}]/u.test(message)) return false;
  return !BANNED.some((w) => message.toLowerCase().includes(w));
}
EOF
w server/routes/messages.ts <<'EOF'
import { Router } from "express";
import { suggestMessages } from "../ai/suggest";
import { fitsOnCake } from "../ai/judge";

export const messagesRouter = Router();
const calls = new Map<string, number>(); // ip -> calls this hour; resets when the server restarts

messagesRouter.post("/messages/suggest", async (req, res) => {
  const ip = req.ip ?? "?";
  const used = calls.get(ip) ?? 0;
  if (used >= 10) return res.status(429).json({ error: "Try again later" });
  calls.set(ip, used + 1);
  const suggestions = (await suggestMessages(String(req.body.occasion ?? ""))).filter(fitsOnCake).slice(0, 3);
  res.json({ suggestions });
});
EOF
w server/index.ts <<'EOF'
import express from "express";
import { menuRouter } from "./routes/menu";
import { ordersRouter } from "./routes/orders";
import { checkoutRouter } from "./routes/checkout";
import { webhookRouter } from "./routes/webhook";
import { messagesRouter } from "./routes/messages";

const app = express();
app.use("/api", webhookRouter); // before express.json(): Stripe signs the raw body
app.use(express.json());
app.use("/api", menuRouter);
app.use("/api", ordersRouter);
app.use("/api", checkoutRouter);
app.use("/api", messagesRouter);

app.listen(3001, () => console.log("Crumb API on :3001"));
EOF
python3 - <<'PY'
s = open("web/src/pages/CakeDetail.tsx").read()
s = s.replace('  const [message, setMessage] = useState("");\n',
 '  const [message, setMessage] = useState("");\n  const [occasion, setOccasion] = useState("");\n  const [ideas, setIdeas] = useState<string[]>([]);\n  async function suggest() {\n    const r = await api<{ suggestions: string[] }>("/messages/suggest", { method: "POST", body: JSON.stringify({ occasion }) });\n    setIdeas(r.suggestions);\n  }\n')
s = s.replace('      <button onClick={() => { addToCart',
 '      <input placeholder="What is the occasion?" value={occasion} onChange={(e) => setOccasion(e.target.value)} />\n      <button onClick={suggest}>Suggest a message</button>\n      {ideas.map((m) => <button key={m} onClick={() => setMessage(m)}>{m}</button>)}\n      <button onClick={() => { addToCart')
open("web/src/pages/CakeDetail.tsx", "w").write(s)
PY
w tests/judge.test.ts <<'EOF'
import { describe, it, expect } from "vitest";
import { fitsOnCake } from "../server/ai/judge";

describe("fitsOnCake", () => {
  it("accepts a short message", () => expect(fitsOnCake("Happy 30th, Marta!")).toBe(true));
  it("rejects a message longer than 40 characters", () => expect(fitsOnCake("x".repeat(41))).toBe(false));
  it("rejects a banned word", () => expect(fitsOnCake("You stupid genius")).toBe(false));
});
EOF
git add -A && git commit -q -m "AI suggests cake messages; a code check keeps only what fits on a cake"
merge feat/ai-messages 2026-11-19 6

# ---------------------------------------------------------------- PR 7 (open): pickup time slots
at 2026-11-26; git checkout -q -b feat/pickup-slots
python3 - <<'PY'
s = open("server/db/schema.ts").read()
s = s.replace('  paidAt: timestamp("paid_at"),\n});', '  paidAt: timestamp("paid_at"),\n  pickupAt: timestamp("pickup_at"),\n});')
s += '''
export const pickupSlots = pgTable("pickup_slots", {
  id: serial("id").primaryKey(),
  startsAt: timestamp("starts_at").notNull(),
  capacity: integer("capacity").notNull().default(6), // orders the counter can hand out in one half hour
  booked: integer("booked").notNull().default(0),
});
'''
open("server/db/schema.ts", "w").write(s)
PY
w server/routes/slots.ts <<'EOF'
import { Router } from "express";
import { gt, sql, and } from "drizzle-orm";
import { db } from "../db/client";
import { pickupSlots } from "../db/schema";

export const slotsRouter = Router();

slotsRouter.get("/slots", async (_req, res) => {
  const rows = await db.select().from(pickupSlots)
    .where(and(gt(pickupSlots.startsAt, new Date()), sql`${pickupSlots.booked} < ${pickupSlots.capacity}`));
  res.json(rows.map((s) => ({ id: s.id, startsAt: s.startsAt, left: s.capacity - s.booked })));
});
EOF
python3 - <<'PY'
s = open("server/index.ts").read()
s = s.replace('import { messagesRouter } from "./routes/messages";\n', 'import { messagesRouter } from "./routes/messages";\nimport { slotsRouter } from "./routes/slots";\n')
s = s.replace('app.use("/api", messagesRouter);\n', 'app.use("/api", messagesRouter);\napp.use("/api", slotsRouter);\n')
open("server/index.ts", "w").write(s)
s = open("web/src/pages/Checkout.tsx").read()
s = s.replace('  const [busy, setBusy] = useState(false);\n', '  const [busy, setBusy] = useState(false);\n  const [slot, setSlot] = useState<number | null>(null);\n  const slots = useSlots();\n')
s = s.replace('      <button disabled={busy} onClick={payNow}>Pay now</button>\n',
 '      <fieldset>\n        <legend>Pickup time</legend>\n        {slots.map((s) => (\n          <label key={s.id}><input type="radio" name="slot" onChange={() => setSlot(s.id)} /> {new Date(s.startsAt).toLocaleString()} ({s.left} left)</label>\n        ))}\n      </fieldset>\n      <button disabled={busy || slot === null} onClick={payNow}>Pay now</button>\n')
s = s.replace('import { readCart, clearCart } from "../cart";\n', 'import { readCart, clearCart } from "../cart";\nimport { useSlots } from "../slots";\n')
open("web/src/pages/Checkout.tsx", "w").write(s)
PY
w web/src/slots.ts <<'EOF'
import { useEffect, useState } from "react";
import { api } from "./api";

export type Slot = { id: number; startsAt: string; left: number };

export function useSlots(): Slot[] {
  const [slots, setSlots] = useState<Slot[]>([]);
  useEffect(() => { api<Slot[]>("/slots").then(setSlots).catch(() => setSlots([])); }, []);
  return slots;
}
EOF
git add -A && git commit -q -m "Pickup time slots: table, API and picker on checkout (slot not yet saved on the order)"
git checkout -q main

# ---------------------------------------------------------------- PR 8 (open): admin order board
at 2026-12-01; git checkout -q -b feat/admin-board
w server/routes/admin.ts <<'EOF'
import { Router } from "express";
import { desc, eq } from "drizzle-orm";
import { db } from "../db/client";
import { orders } from "../db/schema";

export const adminRouter = Router();

adminRouter.use((req, res, next) => {
  if (req.headers["x-admin-token"] !== process.env.ADMIN_TOKEN) return res.status(401).end();
  next();
});

adminRouter.get("/admin/orders", async (_req, res) => {
  res.json(await db.select().from(orders).orderBy(desc(orders.createdAt)).limit(100));
});

adminRouter.patch("/admin/orders/:id", async (req, res) => {
  const status = String(req.body.status);
  if (!["ready", "picked_up"].includes(status)) return res.status(400).json({ error: "Bad status" });
  await db.update(orders).set({ status }).where(eq(orders.id, Number(req.params.id)));
  res.json({ ok: true });
});
EOF
w web/src/pages/AdminOrders.tsx <<'EOF'
import { useEffect, useState } from "react";

type Order = { id: number; name: string; status: string; totalCents: number };

export default function AdminOrders() {
  const [orders, setOrders] = useState<Order[]>([]);
  const token = localStorage.getItem("crumb-admin") ?? "";
  const load = () => fetch("/api/admin/orders", { headers: { "x-admin-token": token } }).then((r) => r.json()).then(setOrders);
  useEffect(() => { load(); }, []);
  async function mark(id: number, status: string) {
    await fetch(`/api/admin/orders/${id}`, { method: "PATCH", headers: { "Content-Type": "application/json", "x-admin-token": token }, body: JSON.stringify({ status }) });
    load();
  }
  return (
    <main>
      <h1>Orders</h1>
      {orders.map((o) => (
        <div key={o.id}>#{o.id} {o.name} - {o.status}
          <button onClick={() => mark(o.id, "ready")}>Ready</button>
          <button onClick={() => mark(o.id, "picked_up")}>Picked up</button>
        </div>
      ))}
    </main>
  );
}
EOF
python3 - <<'PY'
s = open("server/index.ts").read()
s = s.replace('import { messagesRouter } from "./routes/messages";\n', 'import { messagesRouter } from "./routes/messages";\nimport { adminRouter } from "./routes/admin";\n')
s = s.replace('app.use("/api", messagesRouter);\n', 'app.use("/api", messagesRouter);\napp.use("/api", adminRouter);\n')
open("server/index.ts", "w").write(s)
s = open("web/src/main.tsx").read()
s = s.replace('import OrderStatus from "./pages/OrderStatus";\n', 'import OrderStatus from "./pages/OrderStatus";\nimport AdminOrders from "./pages/AdminOrders";\n')
s = s.replace('      <Route path="/order/:id" element={<OrderStatus />} />\n', '      <Route path="/order/:id" element={<OrderStatus />} />\n      <Route path="/admin/orders" element={<AdminOrders />} />\n')
open("web/src/main.tsx", "w").write(s)
PY
git add -A && git commit -q -m "Admin order board: list orders, mark ready and picked up"
git checkout -q main
unset GIT_AUTHOR_DATE GIT_COMMITTER_DATE
echo "ok: $(pwd) on main at $(git rev-parse --short HEAD); open branches: $(git branch --format='%(refname:short)' | grep -v '^main$' | tr '\n' ' ')"

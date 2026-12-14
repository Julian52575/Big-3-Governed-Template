const express = require("express");
const { z } = require("zod");
const db = require("./db");
const route = require("./route");

const newItem = z.object({ name: z.string().trim().min(1).max(200) });
const item = z.object({
  id: z.string(),
  name: z.string(),
  createdAt: z.string().meta({ format: "date-time" }),
});

const app = express();
app.use(express.json());

// Traefik strips the /api prefix, so routes are mounted at the root.
// Declare them with route(), then run `just doc_api-generate`.
route(app, "get", "/health", {
  summary: "Liveness check",
  responses: { 200: { description: "The API is up", schema: z.object({ status: z.string() }) } },
}, (_req, res) => res.json({ status: "ok" }));

route(app, "get", "/items", {
  summary: "List items, oldest first",
  responses: { 200: { description: "The items", schema: z.array(item) } },
}, async (_req, res) => {
  res.json(await db.item.findMany({ orderBy: { createdAt: "asc" } }));
});

route(app, "post", "/items", {
  summary: "Create an item",
  body: newItem,
  responses: { 201: { description: "The created item", schema: item } },
}, async (req, res) => {
  res.status(201).json(await db.item.create({ data: req.body }));
});

module.exports = app;

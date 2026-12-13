const { z } = require("zod");

// Declares a route once: the same schemas validate requests and document them.
function route(app, method, path, { summary, body, responses }, handler) {
  (app.locals.routes ??= []).push({ method, path, summary, body, responses });
  app[method](path, async (req, res) => {
    if (body) {
      const parsed = body.safeParse(req.body);
      if (!parsed.success) {
        return res.status(400).json({ error: z.treeifyError(parsed.error) });
      }
      req.body = parsed.data;
    }
    await handler(req, res);
  });
}

module.exports = route;

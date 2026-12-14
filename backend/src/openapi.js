// Builds openapi.json from the routes declared with route(): `just doc_api-generate`.
const { z } = require("zod");

function content(schema, io) {
  const json = z.toJSONSchema(schema, { io });
  delete json.$schema;
  return { "application/json": { schema: json } };
}

function operation({ path, summary, body, responses }) {
  const parameters = [...path.matchAll(/:(\w+)/g)].map(([, name]) => (
    { name, in: "path", required: true, schema: { type: "string" } }
  ));
  const documented = Object.entries(responses).map(([status, { description, schema }]) => (
    [status, { description, ...(schema && { content: content(schema, "output") }) }]
  ));
  if (body && !responses[400]) documented.push(["400", { description: "Invalid body" }]);
  return {
    summary,
    ...(parameters.length && { parameters }),
    ...(body && { requestBody: { required: true, content: content(body, "input") } }),
    responses: Object.fromEntries(documented),
  };
}

function build(app) {
  const paths = {};
  for (const declared of app.locals.routes) {
    const path = declared.path.replace(/:(\w+)/g, "{$1}");
    (paths[path] ??= {})[declared.method] = operation(declared);
  }
  return {
    openapi: "3.1.0",
    info: { title: "Backend API", version: "0.0.0" },
    servers: [{ url: "/api" }],
    paths,
  };
}

module.exports = build;

if (require.main === module) {
  process.stdout.write(`${JSON.stringify(build(require("./app")), null, 2)}\n`);
}

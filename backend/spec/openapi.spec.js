jest.mock("../src/db", () => ({}));

const app = require("../src/app");
const build = require("../src/openapi");
const spec = require("../openapi.json");

// Only routes declared on `app` are seen; extend this if you mount routers.
const served = app.router.stack
  .filter((layer) => layer.route)
  .flatMap(({ route }) =>
    Object.keys(route.methods).map((method) => `${method} ${route.path.replace(/:(\w+)/g, "{$1}")}`),
  );

const methods = ["get", "put", "post", "delete", "patch", "options", "head"];
const documented = Object.entries(spec.paths).flatMap(([path, operations]) =>
  Object.keys(operations)
    .filter((key) => methods.includes(key))
    .map((method) => `${method} ${path}`),
);

test("openapi.json documents exactly the routes the app serves", () => {
  expect(documented.sort()).toEqual(served.sort());
});

test("openapi.json is up to date (run `just doc_api-generate`)", () => {
  expect(spec).toEqual(JSON.parse(JSON.stringify(build(app))));
});
